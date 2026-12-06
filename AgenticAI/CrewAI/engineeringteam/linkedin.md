# LinkedIn post: Engineering Team

## Post text

Agentic AI in practice: AI engineering team with CrewAI that turns plain-English requirements into a designed, tested and deployed web application.

CrewAI. Each agent is defined by a role, a goal and a backstory, with its own LLM and tools. Four specialists collaborate: an Engineering Lead, a Backend Engineer, a Frontend Engineer and a Test Engineer.

Agent orchestration. A CrewAI Flow coordinates three stages. The Engineering Lead produces the design and a structured delegation plan: an interface contract plus one brief per engineer. Event-driven listeners then run the backend and frontend builds in parallel, and a join starts testing and integration once both are complete.

Tools. The agents work through custom CrewAI tools that read, write and execute code in an isolated sandbox, so every result is verified by running the code, not by the model's own judgement.

MCP servers. The Lead and the Frontend Engineer connect to the Context7 MCP server for current library documentation, which keeps the generated code aligned with the latest APIs rather than outdated training data.

Agentic techniques. Contract-first planning makes parallel work possible, a test-and-fix loop lets the team correct its own defects, and per-agent model routing balances cost and capability across Gemini and GPT. Every flow step, task, LLM call and tool call is traced live.

The system runs as a single Docker container on Render, with FastAPI serving the builder and the generated application.

Live app: https://engineering-team-uvgz.onrender.com

#AgenticAI #CrewAI #MultiAgentSystems #AIAgents #MCP #ModelContextProtocol #LLM #GenerativeAI #Python

## Visuals

Recommended: post the carousel PDF as a LinkedIn document (Start a post → More → Add a document), titled "Agentic AI Engineering Team". LinkedIn shows it as swipeable slides.

- Carousel: [docs/linkedin/agentic-engineering-team-carousel.pdf](docs/linkedin/agentic-engineering-team-carousel.pdf) (5 square slides)

Or attach the slides as images, in this order (1200 × 1200 px each):

| # | File | Shows |
|---|---|---|
| 1 | [01-overview.png](docs/linkedin/01-overview.png) | The system: CrewAI Flow orchestration, four agents, LLMs, CrewAI tools and the Context7 MCP server |
| 2 | [02-orchestration.png](docs/linkedin/02-orchestration.png) | Agent orchestration: plan, parallel fan-out, fan-in verification, the Pydantic hand-off and shared flow state |
| 3 | [03-agents-tools-mcp.png](docs/linkedin/03-agents-tools-mcp.png) | Each agent's LLM, tools and MCP server, and how a CrewAI agent is composed |
| 4 | [04-agentic-techniques.png](docs/linkedin/04-agentic-techniques.png) | Eight agentic AI techniques used in the build |
| 5 | [05-live-app.png](docs/linkedin/05-live-app.png) | The running builder at the live URL |

![Overview](docs/linkedin/01-overview.png)

![Orchestration](docs/linkedin/02-orchestration.png)

![Agents, tools and MCP](docs/linkedin/03-agents-tools-mcp.png)

![Agentic techniques](docs/linkedin/04-agentic-techniques.png)

![Live app](docs/linkedin/05-live-app.png)

Each slide is built from the HTML file of the same name in [docs/linkedin/](docs/linkedin/) (shared styles in `slides.css`). To change a slide, edit its HTML and screenshot it again at 1200 × 1200.

## Before posting

- The live site asks for a username and password (`APP_PASSWORD`). Visitors from LinkedIn will see a login prompt, so either share a demo login on request or mention that access is by request.
- The service runs on Render's free instance, which sleeps after 15 minutes without traffic and takes about a minute to wake up.
- Builds use the API keys set on the service. Anyone with the login can spend them.
