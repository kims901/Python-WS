# Deployment

## Production links

- **Live app:** [deepresearch-rbes.onrender.com](https://deepresearch-rbes.onrender.com)
- **Render service dashboard:** [dashboard.render.com](https://dashboard.render.com/)
- **OpenAI traces:** [Trace logs](https://platform.openai.com/logs?api=traces)

Use the Render dashboard to inspect the service, review deploys, and check runtime logs. OpenAI trace logs show agent runs when tracing is enabled for the configured OpenAI project.

## Required environment variables

Configure these as secrets/environment variables in Render. Do not commit their values to the repository.

| Variable | Used for |
| --- | --- |
| `OPENAI_API_KEY` | OpenAI Agents SDK and model requests |
| `TAVILY_API_KEY` | Web search through the Tavily MCP server |
| `PUSHOVER_TOKEN` | Pushover notification server |
| `PUSHOVER_USER` | Pushover notification recipient |

Optional settings:

- `DEFAULT_MODEL_NAME` — model name; defaults to `gpt-5.4-mini`.
- `HOW_MANY_SEARCHES` — number of search queries planned; defaults to `3`.

The deployment also needs Python 3.12+ and Node.js/npm because Tavily and Pushover run as `npx`-launched MCP servers.

## Run locally with Docker

The `Dockerfile` builds an image with Python 3.12 and Node.js 22 and starts Gradio on `0.0.0.0:7860`.

```bash
# Build the image (repeat after changing code or dependencies)
docker build -t deepresearch .

# Run it
docker run --rm -p 7860:7860 --env-file .env --name deepresearch deepresearch
```

Then open `http://localhost:7860`.
