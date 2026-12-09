# Build dependencies in a separate stage so the runtime image stays small.
FROM python:3.13-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Copy only dependency definitions first to preserve Docker layer caching.
COPY pyproject.toml uv.lock ./

# Install locked runtime dependencies without cache mounts (Cloud Build compatible).
RUN uv sync --locked --no-install-project --no-cache

# Runtime image: same Python base as the builder, without uv or build tools.
FROM python:3.13-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    PATH="/app/.venv/bin:${PATH}" \
    PORT=8080

WORKDIR /app

# Run as an unprivileged user. Cloud Run supplies PORT (8080 by default).
RUN groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --home-dir /app --no-create-home app

COPY --from=builder --chown=10001:10001 /app/.venv /app/.venv
COPY --chown=10001:10001 app/ /app/app/

USER 10001:10001

EXPOSE 8080

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]