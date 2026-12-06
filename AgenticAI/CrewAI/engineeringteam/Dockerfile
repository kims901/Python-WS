# Engineering Team builder UI for Render (or any Docker host with one public port).
FROM python:3.13-slim

# uv runs the project and, at build time, the sandbox project the agents work in.
COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    GRADIO_ANALYTICS_ENABLED=False \
    HOSTED=1

WORKDIR /app

# Dependencies first, so code changes do not reinstall them.
COPY pyproject.toml uv.lock .python-version ./
RUN UV_COMPILE_BYTECODE=1 uv sync --frozen --no-install-project

COPY src ./src
RUN UV_COMPILE_BYTECODE=1 uv sync --frozen

# Warm uv's cache with gradio: every build resets sandbox/ and runs `uv add gradio`,
# which is then fast and does not download gradio again.
RUN mkdir /tmp/warm && cd /tmp/warm \
    && uv init --bare --no-workspace --python 3.13 && uv add gradio \
    && cd / && rm -rf /tmp/warm

# Render sends traffic to $PORT (10000 by default); server.py binds 0.0.0.0:$PORT.
EXPOSE 10000
CMD ["/app/.venv/bin/ui"]
