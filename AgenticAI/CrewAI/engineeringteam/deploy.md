# Deploying Engineering Team on Render

This guide puts the Engineering Team builder online as a Render **Web Service** built from the `Dockerfile` in this folder. It starts from a clean slate: first remove the old Render service and Blueprint, then create a new service.

- **Repository:** `kims901/Python-WS`, branch `main`
- **App folder (Root Directory):** `AgenticAI/CrewAI/engineeringteam`
- **Runtime:** Docker
- **Instance type:** Free (see the memory note below)

## Why a Docker Web Service, created by hand

- The builder is a **Gradio + FastAPI server**, so it must be a **Web Service**, not a Static Site.
- It needs **uv and Python 3.13 at runtime**, not only at build time: every build resets `sandbox/` with `uv init` and `uv add gradio`, and the agents run their code with `uv run`. The `Dockerfile` installs uv, the locked dependencies and a warm gradio cache, so the Docker runtime is the right choice.
- The service is created **by hand** rather than from the Blueprint (`render.yaml`). With one service, the dashboard shows every setting in one place, and you avoid the Blueprint's catch that `sync: false` values are only asked for once. `render.yaml` can stay in the repo; Render only reads it if you create a Blueprint, which this guide does not.

## How the hosted version works

Render gives a web service one public port, so the hosted app runs differently from a local run. The code is in `src/engineering_team/server.py`.

| | Local (`uv run ui`) | Hosted (Render) |
|---|---|---|
| Builder UI | `http://127.0.0.1:7860` | `https://<service>.onrender.com/`, served by uvicorn on `0.0.0.0:$PORT` |
| Generated app | its own port (7861), opens in a new tab | same public port, at `/preview/` (reverse proxy to port 7861 inside the container) |
| Login | none | HTTP Basic auth on every page when `APP_PASSWORD` is set |
| Health check | none | `/healthz` returns `ok` (no login needed) |

Hosted mode turns on by itself: Render sets `RENDER=true`, and the image also sets `HOSTED=1`. The app already binds to `0.0.0.0` and reads Render's `PORT` (10000 by default), so no code change is needed.

---

## Step 1. Delete the old Render setup

1. Open the Render Dashboard: https://dashboard.render.com
2. **Delete the Blueprint.** Click **Blueprints** in the left menu, open the Blueprint that points at `AgenticAI/CrewAI/engineeringteam/render.yaml`, then **Settings → Delete Blueprint**. Deleting a Blueprint does not always delete the services it created, so continue with the next step either way.
3. **Delete the old service.** Open the old `engineering-team` service (for example `engineering-team-uvgz`), then **Settings**, scroll to the bottom and click **Delete Web Service**. Type the name to confirm. This also removes its deploys, logs, environment variables and any custom domain.
4. If you made an **Environment Group** for this app, you can delete it under **Environment Groups**. This guide does not use one.

## Step 2. Pick a new site password

The old site password was written in a file in this public repository, so treat it as known to anyone. Choose a **new, long password** that you have not used anywhere else, and keep it only in Render's Environment tab and your password manager. Do not write it in any file in the repo.

## Step 3. Push the latest code

Render builds from GitHub, so commit and push this folder (including this `deploy.md`) to `main` before creating the service. Never commit `.env`: it is in `.gitignore` and `.dockerignore`.

## Step 4. Create the Web Service

1. In the Dashboard, click **+ New → Web Service**.
2. Choose **Git Provider**, connect GitHub if asked, and select **`kims901/Python-WS`**.
3. Fill in the form exactly as below. Paths are case sensitive (`AgenticAI/CrewAI/engineeringteam`, all lower case at the end).

   | Setting | Value |
   |---|---|
   | Name | `engineering-team` (any name; it becomes `https://<name>.onrender.com`, with a random suffix if taken) |
   | Project | optional |
   | Language | **Docker** |
   | Branch | `main` |
   | Region | the one closest to you, for example Virginia (US East) |
   | Root Directory | `AgenticAI/CrewAI/engineeringteam` |
   | Dockerfile Path | `./Dockerfile` (relative to the Root Directory) |
   | Docker Build Context Directory | `.` (relative to the Root Directory) |
   | Docker Command | leave empty (the image's `CMD` runs `/app/.venv/bin/ui`) |
   | Instance Type | **Free** |

4. Under **Environment Variables**, add the variables from the table in the next section. Use **Add Environment Variable** for each, or **Add from .env** and paste the block shown below the table.
5. Open **Advanced** and set:

   | Setting | Value |
   |---|---|
   | Health Check Path | `/healthz` |
   | Auto-Deploy | **On Commit** |
   | Pre-Deploy Command | leave empty |
   | Secret Files, Disks | none |

6. Click **Deploy Web Service**. The first build takes several minutes (it installs the locked dependencies and pre-caches gradio).
7. Keep the service at **one instance**. Build state, traces and the log are kept in memory, so it must never scale out.

## Step 5. Environment variables

Set these in the service's **Environment** tab. Render does not read a `.env` file. Values marked **secret** are private: never put them in the repository, a screenshot or a post.

| Variable | Required | Secret | Value | What it is for | Where to get it |
|---|---|---|---|---|---|
| `GEMINI_API_KEY` | Yes for the default models | **Secret** | `AIza...` | Gemini models. Every agent's default model (and the "Free" preset) is Gemini Flash or Flash-Lite | https://aistudio.google.com/apikey → **Create API key** |
| `OPENAI_API_KEY` | Only for GPT models | **Secret** | `sk-...` | GPT-5 nano and GPT-5.4 nano, when you pick them in the UI (the "GPT" preset) | https://platform.openai.com/api-keys → **Create new secret key** |
| `APP_PASSWORD` | Strongly recommended | **Secret** | your new password from Step 2 | Turns on the login for every page except `/healthz`. Without it, anyone with the URL can run builds on your keys and run agent-written code in the container | You choose it |
| `APP_USERNAME` | No | No | a login name of your choice | Login name for the site (default `admin`) | You choose it |

Paste-ready block for **Add from .env** (replace the placeholders; leave out `OPENAI_API_KEY` if you only use Gemini):

```env
GEMINI_API_KEY=your-gemini-key
OPENAI_API_KEY=your-openai-key
APP_USERNAME=your-login-name
APP_PASSWORD=your-new-long-password
```

Variables you do **not** set:

| Variable | Why not |
|---|---|
| `PORT` | Render sets it (10000) and the app listens on it |
| `RENDER` | Render sets it to `true`; it turns on hosted mode |
| `HOSTED` | Already `1` in the image |
| `PYTHON_VERSION` | Only for the native Python runtime; the image has Python 3.13 |

Before a build starts, the UI checks that the selected models' keys are present and names any that are missing. After changing a variable, click **Save, rebuild, and deploy** (or **Save and deploy**).

## Step 6. Check the deploy

1. Watch **Events** and **Logs**. A good deploy shows uvicorn running on `0.0.0.0:10000` and the event **Deploy live**.
2. Open `https://<your-service>.onrender.com/healthz`. It should show `ok` without asking for a login.
3. Open `https://<your-service>.onrender.com/`. The browser asks for the username and password you set; then the builder loads.
4. Run a build with the example requirements and the Free (Gemini) preset. Follow the progress in the UI and in the **Logs** tab (CrewAI's verbose output).
5. When the build finishes, open the `/preview/` link in the result panel to use the generated app.

## Free instance notes

- **Cold starts.** A free web service stops after about 15 minutes without traffic, and the next visit takes about a minute to wake it. An open builder page keeps it awake, because it polls every second.
- **Memory.** A free instance has 0.1 CPU and 512 MB. During a build the container runs the builder UI, the crew and finally the generated Gradio app, plus `uv` installing gradio into the sandbox. If the service restarts during a build (out of memory), the build is lost: move to a larger instance type under **Settings → Instance Type** (1 CPU / 2 GB is the reliable choice). Check Render's pricing page before changing.
- **Gemini free tier.** About 20 requests a day per model. A `429 RESOURCE_EXHAUSTED` error means the quota is used up: wait for the reset, switch models, or use the GPT preset.
- **One build at a time, nothing persists.** All visitors share one build. The disk resets on every deploy and restart, so the generated app disappears with it.
- **Agent-written code runs in the container** with its network access. Keep the site behind `APP_PASSWORD` and put no other secrets in the service's environment.

## Optional: custom domain on kims901.com (Cloudflare)

1. In Render, open the service → **Settings → Custom Domains → + Add Custom Domain** and enter the name you want, for example `team.kims901.com`. Render shows the target, `<your-service>.onrender.com`.
2. In Cloudflare, open **kims901.com → DNS → Records → Add record**:

   | Type | Name | Target | Proxy status | TTL |
   |---|---|---|---|---|
   | CNAME | `team` | `<your-service>.onrender.com` | **DNS only** (grey cloud) | Auto |

3. Back in Render, click **Verify**. Render issues the HTTPS certificate by itself; this can take a few minutes.
4. Keep the record on **DNS only**. With the orange-cloud proxy on, Render cannot verify the domain or renew its certificate, and Cloudflare's proxy can cut off the streamed progress updates.

A custom domain also keeps your links stable if you ever recreate the service.

## Updating

With Auto-Deploy **On Commit**, every push to `main` redeploys the service. A redeploy restarts the container, so a build in progress is lost. To limit redeploys to this app, set **Settings → Build Filters → Included Paths** to `AgenticAI/CrewAI/engineeringteam/**`.

## Test the image locally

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

| What you see | Cause and fix |
|---|---|
| "Root directory ... does not exist" | The Root Directory is misspelled. Copy it from this guide. |
| Deploy fails at `uv sync --frozen` | `uv.lock` is out of date. Run `uv lock`, commit and push. |
| Health check fails, service restarts | The app did not start. Read **Logs**; usually an import error or a file missing from the commit. |
| Service restarts during a build | Out of memory. Move to a larger instance type. |
| "Add GEMINI_API_KEY / OPENAI_API_KEY to the service's environment variables" | That key is missing in **Environment**. Add it and retry. |
| `429 RESOURCE_EXHAUSTED` | Gemini free-tier quota reached. Wait, switch model, or use GPT. |
| `/preview/` shows "No generated app is running yet" | No build has finished since the last restart. |
| Browser keeps asking for the password | Wrong username or password. Check `APP_USERNAME` (default `admin`) and `APP_PASSWORD`. |
