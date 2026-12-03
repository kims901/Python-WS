# LinkedIn post

Introducing Deep Research: a multi-agent orchestration system that transforms a single question into a comprehensive, well-structured research report.

At its core, a Research Manager coordinates specialized Planner, Search, and Writer agents as tools, then transfers control to a Notification agent through a handoff, uniting both foundational orchestration patterns within a single workflow.

The Planner and Writer produce typed, schema-validated outputs, while the agents connect to external systems through MCP servers: Tavily for real-time web search and Pushover for notifications.

A custom trace processor brings full observability to the orchestration, streaming every agent run, tool call, MCP interaction, and handoff to the interface in real time.

Powered by OpenAI's GPT-5.4 mini, built with Python, the OpenAI Agents SDK, and Gradio, and deployed on Render.

Explore it here: https://deepresearch-rbes.onrender.com

#AgenticAI #MultiAgentSystems #AIOrchestration #OpenAI #MCP

## Images

Attach both images, in this order (1080×1350, LinkedIn's 4:5 portrait format, rendered at 2×):

1. [Agent architecture](images/agent-collaboration.png)
2. [Request lifecycle](images/research-lifecycle.png)

Before posting, open the live link in a browser to confirm the Render service is awake. Free Render services can take 30–60 seconds to start after being idle.
