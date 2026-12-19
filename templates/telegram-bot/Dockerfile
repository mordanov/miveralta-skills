# syntax=docker/dockerfile:1
FROM python:__PYTHON_VERSION__-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.12 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY app ./app
COPY alembic.ini ./  # [db]
COPY migrations ./migrations  # [db]

FROM python:__PYTHON_VERSION__-slim AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PATH="/app/.venv/bin:$PATH" \
    TELEGRAM_HEALTH_FILE=/tmp/bot-heartbeat
RUN groupadd --gid 10001 app \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=builder --chown=10001:10001 /app /app
USER 10001:10001
# Healthy when the heartbeat file was written in the last 120 seconds.
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import os, time; p = os.environ['TELEGRAM_HEALTH_FILE']; raise SystemExit(0 if time.time() - os.path.getmtime(p) < 120 else 1)"]
# No migrations here: run the one-shot migrate service instead (D-19).
CMD ["python", "-m", "app.main"]
