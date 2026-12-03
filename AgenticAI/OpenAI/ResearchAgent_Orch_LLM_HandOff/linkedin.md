# LinkedIn post

Introducing Deep Research: a multi-agent orchestration system that turns one question into a comprehensive research report.
A central Research Manager coordinates Planner, Search, and Writer agents as tools, then transfers control to a Notification agent through a handoff, combining both core orchestration patterns in one workflow.
The Planner and Writer return typed, structured outputs, and agents reach external systems through MCP servers: Tavily for live web search, Pushover for alerts.
A custom trace processor makes the orchestration observable, streaming every agent, tool call, MCP interaction, and handoff to the UI in real time.
Built with Python, the OpenAI Agents SDK, and Gradio, and deployed on Render. Explore it: https://deepresearch-rbes.onrender.com
#AgenticAI #MultiAgentSystems #AIOrchestration #OpenAI #MCP

## Images

Attach both images, in this order (1080×1350, LinkedIn's 4:5 portrait format, rendered at 2×):

1. [Agent architecture](docs/agent-collaboration.png)
2. [Request lifecycle](docs/research-lifecycle.png)

To edit the images, change the HTML in [docs/diagrams/](docs/diagrams/) and run `docs/diagrams/render.sh` (requires Google Chrome).

Before posting, open the live link in a browser to confirm the Render service is awake. Free Render services can take 30–60 seconds to start after being idle.
