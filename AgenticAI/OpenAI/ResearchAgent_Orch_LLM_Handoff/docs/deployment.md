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

## Local run

```bash
# Build the image (repeat after changing code or dependencies)
docker build -t deepresearch .

# Run it
docker run --rm -p 7860:7860 --env-file .env --name deepresearch deepresearch
```

Then open `http://localhost:7860`.

## Hugging Face Spaces (Gradio SDK)

The Space uses the free **Gradio** SDK. Its configuration is the YAML header at the top of `README.md`: `sdk: gradio`, `sdk_version` (keep it equal to the Gradio version in `uv.lock`), `python_version: "3.12"`, and `app_file: src/app.py`. The Space installs Python packages from the root `requirements.txt`. That file also lists `nodejs-wheel`, which provides Node.js 22+ with `node`, `npm`, and `npx` on the `PATH`. The MCP servers need it: `pushover-mcp@2.0.0` requires Node.js 22 or newer, and the Debian `nodejs` package available through `packages.txt` is older. The Space sets Gradio's host and port itself, and it ignores the `Dockerfile`.

1. Create a Space at [huggingface.co/new-space](https://huggingface.co/new-space): choose **Gradio** → **Blank** template, and the free CPU hardware. Make it **Private** unless you add access control, because every run spends your OpenAI and Tavily credits.
2. In the Space's **Settings → Variables and secrets**, add `OPENAI_API_KEY`, `TAVILY_API_KEY`, `PUSHOVER_TOKEN`, and `PUSHOVER_USER` as **secrets**. Optionally add `DEFAULT_MODEL_NAME` and `HOW_MANY_SEARCHES` as variables.
3. From the project folder, sign in with a write token and upload the files (the excludes keep `.env` and local folders out of the Space). The uploaded `README.md` replaces the template's, so its YAML header becomes the Space configuration:

   ```bash
   hf auth login
   hf upload <hf-username>/<space-name> . . --repo-type=space \
     --exclude ".env" ".venv/*" "build/*" "**/__pycache__/*" "**/.DS_Store" \
     --commit-message "Deploy Deep Research"
   ```

4. Watch the **Logs** tab while the Space builds. When the status turns **Running**, the app is at `https://<hf-username>-<space-name>.hf.space`.

To redeploy after changes, run the same `hf upload` command. Free Spaces sleep after a period of inactivity and wake on the next visit. The MCP packages are downloaded by `npx` on the first research run after each start, so that run takes a few seconds longer.
