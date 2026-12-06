# LinkedIn post

Introducing Deep Research: a multi-agent system that turns a single question into a comprehensive, well-structured research report.

The orchestration is LLM-driven: a Research Manager agent decides when to call each specialist, rather than following hard-coded steps.

Tools: the Planner, Search, and Writer agents are exposed to the Manager with as_tool(). The Manager stays in control, calls each one, and gets its result back. The Planner and Writer return validated Pydantic outputs.

Handoffs: once the report is written, the Manager hands control to a Notification agent, which finishes the run. Because that agent owns the final output, the report is captured from the Writer tool with a custom output extractor.

MCP servers: the Search agent uses Tavily for real-time web search, and the Notification agent uses Pushover to send an alert when the report is ready. Both run as stdio MCP servers that stay open for the whole run.

A custom trace processor streams every agent run, tool call, MCP call, and handoff to the UI as a live timeline.

Powered by OpenAI's GPT-5.4 mini, built with Python, the OpenAI Agents SDK, and Gradio, and deployed on Render.

Try it here: https://deepresearch-rbes.onrender.com

#AgenticAI #MultiAgentSystems #AIOrchestration #OpenAI #MCP #Python #OpenAIAgentsSDK

## Images

Attach both images, in this order (1080×1350, LinkedIn's 4:5 portrait format, rendered at 2×):

1. [Agent architecture](images/agent-collaboration.png)
2. [Request lifecycle](images/research-lifecycle.png)

Before posting, open the live link in a browser to confirm the Render service is awake. Free Render services can take 30–60 seconds to start after being idle.
