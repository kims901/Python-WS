# Deploying Engineering Team on Render

This guide puts the Engineering Team builder online as a Render web service, using the Docker image defined in this folder.

## How the hosted version works

Render gives a web service one public port, so the hosted app runs differently from a local run:

| | Local (`uv run ui`) | Hosted (Render) |
|---|---|---|
| Builder UI | `http://127.0.0.1:7860`, opens a browser tab | `https://<service>.onrender.com/` on `0.0.0.0:$PORT` |
| Generated app | its own port (7861), opens in a new tab | same port, at `https://<service>.onrender.com/preview/` |
| Login | none | HTTP Basic auth when `APP_PASSWORD` is set |
| Health check | none | `/healthz` (no login needed) |

Hosted mode switches on by itself on Render (Render sets `RENDER=true`); the Docker image also sets `HOSTED=1`. The code is in `src/engineering_team/server.py`:

- the builder UI is mounted on a FastAPI app served by uvicorn on `$PORT`;
- the generated app still runs inside the container on port 7861, started with `GRADIO_ROOT_PATH=/preview`, and `/preview/...` is a reverse proxy to it (streaming, so Gradio's live queue works);
- one login protects everything, including `/preview/`.

## Files used for deployment

| File | Purpose |
|---|---|
| `Dockerfile` | Python 3.13 image with uv; installs the locked dependencies, pre-caches gradio for the sandbox, runs `ui` |
| `.dockerignore` | keeps `.env`, virtual environments, `sandbox/` and caches out of the image |
| `render.yaml` | Render Blueprint: Docker web service, plan, health check, environment variables |
| `src/engineering_team/server.py` | hosted mode: port binding, `/preview` proxy, login, `/healthz` |

uv is needed at runtime, not only to install: every build resets `sandbox/` with `uv init` and `uv add gradio`, and the agents run their code with `uv run`. The image therefore keeps uv and Python 3.13.

## Before you start

1. **Push the code to GitHub.** The service builds from the repository `kims901/Python-WS`; this project is the folder `AgenticAI/CrewAI/engineeringteam`. Commit and push `Dockerfile`, `.dockerignore`, `render.yaml`, `deployment.md` and the `src/` changes, including `src/engineering_team/tracing/` and `src/engineering_team/server.py`.
2. **Never commit `.env`.** It is in `.gitignore` and `.dockerignore`; API keys go into Render's environment settings instead.
3. **Have the API keys ready** for the models you will use:
   - `GEMINI_API_KEY` for the Gemini models (free tier works, but is limited to about 20 requests a day per model; see Troubleshooting);
   - `OPENAI_API_KEY` for the GPT models.
4. **Choose a password** for the site (`APP_PASSWORD`).

## Option A: deploy with the Blueprint (recommended)

1. In the Render Dashboard, (https://dashboard.render.com/) click **New → Blueprint**.
2. Connect GitHub and select the repository `kims901/Python-WS`.
3. `render.yaml` is not at the repository root, so set **Blueprint Path** to:
   ```
   AgenticAI/CrewAI/engineeringteam/render.yaml
   ```
4. Render lists the `engineering-team` web service and asks for the values of the variables marked `sync: false`:
   - `GEMINI_API_KEY`, `OPENAI_API_KEY`: at least the one(s) for the models you pick;
   - `APP_USERNAME`: optional, defaults to `admin`; I set that to appuser
   - `APP_PASSWORD`: **set it**, or anyone with the URL can run builds on your keys. its Password@12
5. Click **Apply**. The first deploy builds the image; this takes several minutes.

Render reads `sync: false` values only when the Blueprint is first created. To change a key later, edit it under the service's **Environment** tab.

## Option B: create the web service by hand

1. **New → Web Service**, then pick the repository `kims901/Python-WS`.
2. Settings:

   | Setting | Value |
   |---|---|
   | Language / Runtime | Docker |
   | Branch | `main` |
   | Root Directory | `AgenticAI/CrewAI/engineeringteam` |
   | Dockerfile Path | `./Dockerfile` |
   | Docker Build Context | `.` |
   | Instance type | Free, or 1 CPU / 2 GB (`1c-2g`) for reliable builds, see below |
   | Health Check Path | `/healthz` |

3. Under **Environment**, add `GEMINI_API_KEY` and/or `OPENAI_API_KEY`, `APP_PASSWORD`, and optionally `APP_USERNAME`.
4. Click **Create Web Service**.

Leave the start command empty: the image's `CMD` starts the app. Do not set `PORT`; Render's default (10000) is used.

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | for Gemini models | Google AI Studio key |
| `OPENAI_API_KEY` | for GPT models | OpenAI key |
| `APP_PASSWORD` | strongly recommended | enables the login on every page except `/healthz` |
| `APP_USERNAME` | no | login name, default `admin` |
| `PORT` | no | set by Render (10000) |
| `HOSTED` | no | set to `1` in the image; forces hosted mode on hosts other than Render |

The UI checks the selected models' keys before a build starts and reports any key that is missing.

## Choosing an instance type

During a build the container runs three Python processes at once: the builder UI, the crew (CrewAI and the model clients) and, at the end, the generated Gradio app, plus `uv` installing gradio into the sandbox.

- **`free` (0.1 CPU, 512 MB)** is the plan in `render.yaml`, so the Blueprint deploys without payment details. It is slow and may run out of memory during a build; Render then restarts the service and the build is lost.
- **`1c-2g` (1 CPU, 2 GB)** is the reliable choice if the free type keeps restarting: change `plan:` in `render.yaml`, or pick the instance type under the service's **Settings**.
- **`0.5c-512mb`** (Starter) costs less than `1c-2g` but has the same 512 MB memory risk as `free`.
- The **free** type also stops after 15 minutes without incoming traffic and takes about a minute to start again. An open builder page keeps it awake, because it polls every second.

Check Render's pricing page for current prices before choosing.

## After the first deploy

1. Open the service's URL. With `APP_PASSWORD` set, the browser asks for the username and password.
2. Check `https://<service>.onrender.com/healthz` returns `ok`.
3. Run a build with the example requirements. When it finishes, the result panel links to `/preview/`; open it to use the generated app.
4. Watch the **Logs** tab in Render for CrewAI's verbose output and any errors.

## Updating

With `autoDeployTrigger: commit`, every push to `main` redeploys the service. For a manual service, the default is the same. A redeploy restarts the container: a build in progress is lost and the sandbox is wiped.

## Limitations of the hosted version

- **One build at a time.** All visitors share one build; a second visitor sees the running build's progress, and **Build app** stays disabled until it ends.
- **One instance only.** Build state, traces and the log are in memory, so do not scale beyond one instance (`numInstances: 1`).
- **Nothing persists.** The container's disk is reset on every deploy and restart; the generated app and its data disappear with it. Download anything you need from `/preview/` before redeploying.
- **The generated app is replaced** by the next build, and `/preview/` shows a "No generated app is running yet" page until a build finishes.
- **Agent-written code runs in the container.** The agents write and run Python in `sandbox/` with the container's permissions and network access. Keep the site behind `APP_PASSWORD` and do not put other secrets in the service's environment.

## Testing the image locally

With Docker running:

```bash
cd AgenticAI/CrewAI/engineeringteam
docker build -t engineering-team .
docker run --rm -p 10000:10000 --env-file .env -e APP_PASSWORD=test engineering-team
```

Then open `http://localhost:10000` (user `admin`, password `test`). To try hosted mode without Docker:

```bash
HOSTED=1 PORT=10000 APP_PASSWORD=test uv run ui
```

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| Deploy fails at `uv sync --frozen` | `uv.lock` is out of date: run `uv lock`, commit and push |
| Health check fails, service restarts | the app did not start: read the **Logs** tab; usually an import error or a missing file in the commit |
| `429 RESOURCE_EXHAUSTED` in the activity log | Gemini free-tier quota reached (about 20 requests a day per model): wait for the reset, use another Gemini model, or switch the agents to GPT models |
| "Add GEMINI_API_KEY / OPENAI_API_KEY to the service's environment variables" | the key is missing from the service's **Environment** tab; add it there (there is no `.env` on Render) and retry |
| Service restarts during a build | out of memory: move to a larger instance type |
| `/preview/` shows "No generated app is running yet" | no build has finished since the last restart |
| Browser keeps asking for the password | the username or password is wrong; check `APP_USERNAME` (default `admin`) and `APP_PASSWORD` |
