# Deploying Deep Research on Render

This guide puts Deep Research online as a Render **Web Service** built from the `Dockerfile` in this folder. It starts from a clean slate: first remove the old Render service, then create a new one.

- **Repository:** `kims901/Python-WS`, branch `main`
- **App folder (Root Directory):** `AgenticAI/OpenAI/ResearchAgent_Orch_LLM_Handoff`
- **Runtime:** Docker
- **Instance type:** Free

## Why Docker (and not Python 3 or a Static Site)

- The app is a **Gradio server**, so it must be a **Web Service**. A Static Site only serves files and cannot run Python (this is why an earlier attempt failed).
- The Tavily and Pushover MCP servers are started with `npx`, so the app needs **Node.js at runtime** as well as Python. The `Dockerfile` builds one image with Python 3.12 and Node.js 22, runs as a non-root user and starts `python app.py`. The Docker runtime guarantees both are present; the native Python runtime does not promise Node.js.
- A Blueprint (`render.yaml`) is not needed for one service. Creating the service by hand keeps every setting visible in the dashboard, and there is nothing to keep in sync.

## How the app listens

The `Dockerfile` sets `GRADIO_SERVER_NAME=0.0.0.0` and `GRADIO_SERVER_PORT=7860`, so Gradio listens on `0.0.0.0:7860`. Render sends traffic to the port in its `PORT` variable (10000 unless you set it). You set **`PORT=7860`** in the service's environment (step 3 below) so Render routes to Gradio's port. No code change is needed.

---

## Step 1. Delete the old Render setup

Do this first so the old service stops using your API keys and does not clash with the new one.

1. Open the Render Dashboard: https://dashboard.render.com
2. **Delete the Blueprint first, if there is one.** Click **Blueprints** in the left menu, open the Blueprint that created Deep Research, then **Settings → Delete Blueprint**. Deleting a Blueprint does not always delete its services, so continue with the next step either way.
3. **Delete the old service.** In **Projects** (or the service list), open the old Deep Research service (for example `deepresearch-rbes`, or a Static Site with the same name), then **Settings**, scroll to the bottom and click **Delete Web Service** (or **Delete Static Site**). Type the name to confirm.
4. Deleting a service also deletes its deploys, logs and environment variables. If the old service had a custom domain, it is released too.
5. If you created an **Environment Group** just for this app, you can delete it under **Environment Groups**. This guide does not use one.

## Step 2. Push the latest code

Render builds from GitHub, so commit and push this folder (including this `deploy.md`) to `main` before creating the service. Never commit `.env`: it is listed in `.gitignore` and `.dockerignore`.

## Step 3. Create the Web Service

1. In the Dashboard, click **+ New → Web Service**.
2. Choose **Git Provider**, connect GitHub if asked, and select **`kims901/Python-WS`**.
3. Fill in the form exactly as below. Paths are case sensitive (`ResearchAgent_Orch_LLM_Handoff`, capital R, A, O, L, H).

   | Setting | Value |
   |---|---|
   | Name | `deepresearch` (any name; it becomes `https://<name>.onrender.com`, with a random suffix if taken) |
   | Project | optional |
   | Language | **Docker** |
   | Branch | `main` |
   | Region | the one closest to you, for example Virginia (US East) |
   | Root Directory | `AgenticAI/OpenAI/ResearchAgent_Orch_LLM_Handoff` |
   | Dockerfile Path | `./Dockerfile` (relative to the Root Directory) |
   | Docker Build Context Directory | `.` (relative to the Root Directory) |
   | Docker Command | leave empty (the image's `CMD` runs `python app.py`) |
   | Instance Type | **Free** |

4. Under **Environment Variables**, add every variable from the table in the next section. Use **Add Environment Variable** for each one, or **Add from .env** and paste the block shown below the table.
5. Open **Advanced** and set:

   | Setting | Value |
   |---|---|
   | Health Check Path | `/` |
   | Auto-Deploy | **On Commit** |
   | Pre-Deploy Command | leave empty |
   | Secret Files, Disks | none |

6. Click **Deploy Web Service**. The first build takes several minutes (it installs Python packages and copies Node.js into the image).

## Step 4. Environment variables

Set these in the service's **Environment** tab. Render does not read a `.env` file, so every value must be here. Values marked **secret** are private: never put them in the repository, a screenshot or a post.

| Variable | Required | Secret | Value | What it is for | Where to get it |
|---|---|---|---|---|---|
| `OPENAI_API_KEY` | Yes | **Secret** | `sk-...` | All agent and model calls through the OpenAI Agents SDK; also sends traces to the OpenAI dashboard | https://platform.openai.com/api-keys → **Create new secret key** |
| `TAVILY_API_KEY` | Yes | **Secret** | `tvly-...` | Web search through the Tavily MCP server (`tavily-mcp`) | https://app.tavily.com → **API Keys** |
| `PUSHOVER_TOKEN` | Yes | **Secret** | 30-character app token | Pushover MCP server: the app token used to send the "report ready" push notification | https://pushover.net → **Create an Application/API Token**, then copy its **API Token/Key** |
| `PUSHOVER_USER` | Yes | **Secret** | 30-character user key | Who receives the push notification | https://pushover.net → **Your User Key** on the dashboard after you sign in |
| `PORT` | Yes on Render | No | `7860` | Tells Render which port Gradio listens on | Type it in as shown |
| `DEFAULT_MODEL_NAME` | No | No | `gpt-5.4-mini` | Model used by every agent (default `gpt-5.4-mini`) | Any model your OpenAI key can use |
| `HOW_MANY_SEARCHES` | No | No | `3` | How many web searches the planner makes per question (default `3`) | A small whole number; more searches cost more |

The four required keys are read when a research run starts. If one is missing, the run fails with a `KeyError` naming it, so set all four even if you never look at the Pushover notifications.

Paste-ready block for **Add from .env** (replace the placeholders with your real values):

```env
OPENAI_API_KEY=your-openai-key
TAVILY_API_KEY=your-tavily-key
PUSHOVER_TOKEN=your-pushover-app-token
PUSHOVER_USER=your-pushover-user-key
PORT=7860
DEFAULT_MODEL_NAME=gpt-5.4-mini
HOW_MANY_SEARCHES=3
```

Do not set `GRADIO_SERVER_NAME` or `GRADIO_SERVER_PORT`; the image already sets them. Do not set `PYTHON_VERSION`; it only applies to the native Python runtime.

After changing a variable, click **Save, rebuild, and deploy** (or **Save and deploy**) so the service picks it up.

## Step 5. Check the deploy

1. Watch the **Events** and **Logs** tabs. A good deploy ends with Gradio's line `Running on local URL: http://0.0.0.0:7860` and the event **Deploy live**.
2. Open `https://<your-service>.onrender.com`. The Deep Research page should load.
3. Run one of the example questions. You should see the live trace fill in, then the report. The first run after a start is slower, because `npx` downloads the Tavily and Pushover MCP packages into its cache.
4. Download the PDF to check the export, and check your phone for the Pushover notification.
5. Optional: open https://platform.openai.com/logs?api=traces to see the agent run trace.

## Free instance notes

- **Cold starts.** A free web service stops after about 15 minutes without traffic. The next visit wakes it, which takes about a minute; the first page load waits for that.
- **Memory.** A free instance has 512 MB. A run starts two Node.js MCP servers next to Python and Gradio. If the logs show the service restarting during a run (out of memory), move to the Starter instance type under **Settings → Instance Type**.
- **Nothing persists.** Finished traces live in memory and are cleared on every restart or deploy. Reports stay only in the visitor's browser and the downloaded PDF.
- **Open to anyone.** The app has no login, so anyone with the URL can run research on your OpenAI and Tavily keys. Set a monthly budget on your OpenAI project (https://platform.openai.com/settings/organization/limits) and keep an eye on Tavily credits.

## Optional: custom domain on kims901.com (Cloudflare)

1. In Render, open the service → **Settings → Custom Domains → + Add Custom Domain** and enter the name you want, for example `research.kims901.com`. Render shows the target, `<your-service>.onrender.com`.
2. In Cloudflare, open **kims901.com → DNS → Records → Add record**:

   | Type | Name | Target | Proxy status | TTL |
   |---|---|---|---|---|
   | CNAME | `research` | `<your-service>.onrender.com` | **DNS only** (grey cloud) | Auto |

3. Back in Render, click **Verify**. Render issues the HTTPS certificate by itself; this can take a few minutes.
4. Keep the record on **DNS only**. With the orange-cloud proxy on, Render cannot verify the domain or renew its certificate.

A custom domain also keeps your links stable: if you ever recreate the service and its `onrender.com` name changes, you only update the Cloudflare record.

## Updating

With Auto-Deploy **On Commit**, every push to `main` that changes this repository redeploys the service. To limit redeploys to this app, set **Settings → Build Filters → Included Paths** to `AgenticAI/OpenAI/ResearchAgent_Orch_LLM_Handoff/**`.

## Run the same image locally

```bash
cd AgenticAI/OpenAI/ResearchAgent_Orch_LLM_Handoff
docker build -t deepresearch .
docker run --rm -p 7860:7860 --env-file .env deepresearch
```

Then open `http://localhost:7860`.

## Troubleshooting

| What you see | Cause and fix |
|---|---|
| "Root directory ... does not exist" | The Root Directory is misspelled or has the wrong capital letters. Copy it from this guide. |
| Service created as a Static Site, or no Docker option | It was created as the wrong type. Delete it and create a **Web Service** with Language **Docker**. |
| "No open ports detected" or the deploy times out | `PORT` is not `7860`. Add `PORT=7860` in **Environment** and redeploy. |
| Run fails with `KeyError: 'TAVILY_API_KEY'` (or another key) | That variable is missing in **Environment**. Add it and redeploy. |
| `npx: command not found` | The service is on the native Python runtime. Recreate it with Language **Docker**. |
| Service restarts during a run | Out of memory on the Free instance. Move to Starter. |
| 401 or quota errors from OpenAI or Tavily | The key is wrong or the account has no credit left. Check the provider's dashboard. |
