import warnings

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from pydantic import BaseModel, Field

from . import patch  # noqa: F401 — applies CrewAI MCP monkey-patch on import
from .model import rpm_limit
from .tools.sandbox_tools import sandbox_tools

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


class DelegationPlan(BaseModel):
    """The Engineering Lead's hand-off to the engineers once the design is done."""

    interface_contract: str = Field(description="Exact backend/frontend contract: modules, signatures, data shapes, exceptions")
    backend_brief: str = Field(description="Instructions for the backend engineer")
    frontend_brief: str = Field(description="Instructions for the frontend engineer")
    test_brief: str = Field(description="Instructions for the test engineer")

@CrewBase
class EngineeringTeam():
    """EngineeringTeam crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    def __init__(self, models: dict[str, str] | None = None):
        """models maps an agent key from agents.yaml to an LLM such as "openai/gpt-5.5";
        agents not listed keep the llm set in agents.yaml."""
        self.models = models or {}

    def _config(self, name: str) -> dict:
        config = dict(self.agents_config[name])  # type: ignore[index]
        if name in self.models:
            config["llm"] = self.models[name]
        return config

    def _llms(self, names=None) -> list:
        return [self._config(name).get("llm", "") for name in names or list(self.agents_config)]  # type: ignore[arg-type]

    def phase_crew(self, agent_names: list[str], task_names: list[str], parallel_crews: int = 1) -> Crew:
        """A crew for one step of the flow, with only the given agents and tasks (in order).

        parallel_crews is how many crews run at the same time in this step; the Gemini
        free-tier request budget (GEMINI_FREE_RPM) is split between them.
        """
        rpm = rpm_limit(self._llms(agent_names), parallel_crews)
        return Crew(
            agents=[getattr(self, name)() for name in agent_names],
            tasks=[getattr(self, name)() for name in task_names],
            process=Process.sequential,
            verbose=True,
            tracing=True,
            max_rpm=rpm,
        )

    @agent
    def engineering_lead(self) -> Agent:
        return Agent(
            config=self._config('engineering_lead'),
            verbose=True,
            mcps=["https://mcp.context7.com/mcp"]
        )

    @agent
    def backend_engineer(self) -> Agent:
        return Agent(
            config=self._config('backend_engineer'),
            verbose=True,
            tools=sandbox_tools
        )
    
    @agent
    def frontend_engineer(self) -> Agent:
        return Agent(
            config=self._config('frontend_engineer'),
            verbose=True,
            tools=sandbox_tools,
            mcps=["https://mcp.context7.com/mcp"],
        )
    
    @agent
    def test_engineer(self) -> Agent:
        return Agent(
            config=self._config('test_engineer'),
            verbose=True,
            tools=sandbox_tools
        )

    @task
    def design_task(self) -> Task:
        return Task(
            config=self.tasks_config['design_task']
        )

    @task
    def delegation_task(self) -> Task:
        return Task(
            config=self.tasks_config['delegation_task'],  # type: ignore[index]
            output_pydantic=DelegationPlan,
        )

    @task
    def code_task(self) -> Task:
        return Task(
            config=self.tasks_config['code_task'],
        )

    @task
    def frontend_task(self) -> Task:
        return Task(
            config=self.tasks_config['frontend_task'],
        )

    @task
    def integration_task(self) -> Task:
        return Task(
            config=self.tasks_config['integration_task'],  # type: ignore[index]
        )

    @task
    def test_task(self) -> Task:
        return Task(
            config=self.tasks_config['test_task'],
        )   

    @crew
    def crew(self) -> Crew:
        """All tasks one after another. Builds normally run through EngineeringFlow (flow.py),
        where the Engineering Lead delegates and engineers work in parallel."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            tracing=True,
            max_rpm=rpm_limit(self._llms()),
        )
