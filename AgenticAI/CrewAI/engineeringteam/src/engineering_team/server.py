"""Hosted mode (Render or any single-port host).

A host such as Render exposes one public port. This module serves the builder UI on it,
and makes the app the crew generates (which runs on an internal port) reachable through
a reverse proxy at PREVIEW_PATH on that same port.

Optional HTTP Basic auth (APP_USERNAME / APP_PASSWORD) protects every route, including
the preview, because a public build page lets anyone spend the API keys and run
agent-written code in the container.
"""
import base64
import os
import secrets

import gradio as gr
import httpx
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response, StreamingResponse
from starlette.background import BackgroundTask

PREVIEW_PATH = "/preview"

# Headers that describe one hop of a connection and must not be forwarded.
HOP_HEADERS = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers",
    "transfer-encoding", "upgrade", "host", "content-length",
}


def is_hosted() -> bool:
    """True on Render (which sets RENDER=true) or when HOSTED is set."""
    return bool(os.environ.get("RENDER") or os.environ.get("HOSTED"))


def _check_basic_auth(request: Request, username: str, password: str) -> bool:
    header = request.headers.get("authorization", "")
    if not header.lower().startswith("basic "):
        return False
    try:
        user, _, given = base64.b64decode(header[6:]).decode().partition(":")
    except ValueError:
        return False
    return secrets.compare_digest(user, username) & secrets.compare_digest(given, password)


def create_app(demo: gr.Blocks, preview_port: str, **gradio_kwargs) -> FastAPI:
    app = FastAPI()
    username = os.environ.get("APP_USERNAME", "admin")
    password = os.environ.get("APP_PASSWORD", "")

    @app.middleware("http")
    async def basic_auth(request: Request, call_next):
        if password and request.url.path != "/healthz" and not _check_basic_auth(request, username, password):
            return Response(status_code=401, headers={"WWW-Authenticate": 'Basic realm="Engineering Team"'})
        return await call_next(request)

    @app.get("/healthz")
    def healthz():
        return PlainTextResponse("ok")

    client = httpx.AsyncClient(base_url=f"http://127.0.0.1:{preview_port}", timeout=None)

    @app.get(PREVIEW_PATH)
    def preview_root():
        return RedirectResponse(PREVIEW_PATH + "/")

    @app.api_route(PREVIEW_PATH + "/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"])
    async def preview(path: str, request: Request):
        """Forward to the generated app, streaming the response (Gradio uses SSE for its queue)."""
        headers = {k: v for k, v in request.headers.items() if k.lower() not in HOP_HEADERS}
        # Gradio builds its public URLs from these plus its root path (GRADIO_ROOT_PATH=PREVIEW_PATH).
        headers["x-forwarded-host"] = request.headers.get("x-forwarded-host") or request.headers.get("host", "")
        headers["x-forwarded-proto"] = request.headers.get("x-forwarded-proto") or request.url.scheme
        upstream = client.build_request(
            request.method, httpx.URL(path="/" + path, query=request.url.query.encode()),
            headers=headers, content=request.stream(),
        )
        try:
            response = await client.send(upstream, stream=True)
        except httpx.ConnectError:
            return HTMLResponse(
                "<p style='font-family:sans-serif'>No generated app is running yet. "
                "Build an app first, then open this page again.</p>",
                status_code=503,
            )
        out_headers = {k: v for k, v in response.headers.items() if k.lower() not in HOP_HEADERS - {"content-length"}}
        return StreamingResponse(
            response.aiter_raw(), status_code=response.status_code, headers=out_headers,
            background=BackgroundTask(response.aclose),
        )

    # Mounted last, so the routes above take precedence over Gradio's catch-all.
    return gr.mount_gradio_app(app, demo, path="", **gradio_kwargs)


def serve(demo: gr.Blocks, preview_port: str, **gradio_kwargs) -> None:
    port = int(os.environ.get("PORT", "10000"))
    app = create_app(demo, preview_port, **gradio_kwargs)
    uvicorn.run(app, host="0.0.0.0", port=port, proxy_headers=True, forwarded_allow_ips="*")
