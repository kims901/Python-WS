"""EngineeringFlow: the Engineering Lead designs, then delegates, and the engineers work in parallel.

    1. plan               Engineering Lead: design_task -> delegation_task (interface contract + briefs)
    2. build_backend   ┐  Backend Engineer:  code_task          ┐ run in parallel,
       build_frontend  ┘  Frontend Engineer: frontend_task      ┘ both from the Lead's contract
    3. run_tests       ┐  Test Engineer:     test_task          ┐ run in parallel, once both
       integrate       ┘  Frontend Engineer: integration_task   ┘ builds above are done

Each step runs its own crew with fresh agent instances, so parallel steps never share an agent.
"""
from crewai.flow.flow import Flow, and_, listen, start
from pydantic import BaseModel

from engineering_team.crew import DelegationPlan, EngineeringTeam

# (task, agent key, step): tasks in steps 2 and 3 run in parallel with the other task of the same step
PIPELINE = [
    ("design_task", "engineering_lead", 1),
    ("delegation_task", "engineering_lead", 1),
    ("code_task", "backend_engineer", 2),
    ("frontend_task", "frontend_engineer", 2),
    ("test_task", "test_engineer", 3),
    ("integration_task", "frontend_engineer", 3),
]
STEP_NAMES = {1: "Design & delegation", 2: "Build · in parallel", 3: "Verify · in parallel"}


class BuildState(BaseModel):
    requirements: str = ""
    models: dict[str, str] = {}
    contract: str = ""
    backend_brief: str = ""
    frontend_brief: str = ""
    test_brief: str = ""


class EngineeringFlow(Flow[BuildState]):

    def _run(self, agent_names: list[str], task_names: list[str], parallel_crews: int = 1):
        team = EngineeringTeam(models=self.state.models)
        crew = team.phase_crew(agent_names, task_names, parallel_crews)
        return crew.kickoff(inputs={
            "requirements": self.state.requirements,
            "contract": self.state.contract,
            "backend_brief": self.state.backend_brief,
            "frontend_brief": self.state.frontend_brief,
            "test_brief": self.state.test_brief,
        })

    @start()
    def plan(self):
        output = self._run(["engineering_lead"], ["design_task", "delegation_task"])
        plan = output.pydantic
        if not isinstance(plan, DelegationPlan):
            raise RuntimeError("The Engineering Lead did not produce a delegation plan.")
        self.state.contract = plan.interface_contract
        self.state.backend_brief = plan.backend_brief
        self.state.frontend_brief = plan.frontend_brief
        self.state.test_brief = plan.test_brief

    @listen(plan)
    def build_backend(self):
        self._run(["backend_engineer"], ["code_task"], parallel_crews=2)

    @listen(plan)
    def build_frontend(self):
        self._run(["frontend_engineer"], ["frontend_task"], parallel_crews=2)

    @listen(and_(build_backend, build_frontend))
    def run_tests(self):
        self._run(["test_engineer"], ["test_task"], parallel_crews=2)

    @listen(and_(build_backend, build_frontend))
    def integrate(self):
        self._run(["frontend_engineer"], ["integration_task"], parallel_crews=2)


def run_flow(requirements: str, models: dict[str, str] | None = None) -> EngineeringFlow:
    flow = EngineeringFlow()
    flow.kickoff(inputs={"requirements": requirements, "models": models or {}})
    return flow
