FROM python:3.13-slim

WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency files first (layer caching — only reinstalls if these change)
COPY pyproject.toml pyproject.toml
COPY uv.lock uv.lock

# Install dependencies from lockfile (no resolution, fully reproducible)
RUN uv sync --frozen --no-dev

# Copy application code
COPY main.py main.py
COPY app/ app/
COPY run_server.sh run_server.sh

RUN chmod +x run_server.sh

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://localhost:8000/health || exit 1

# Use run_server.sh instead of direct uvicorn command
CMD ["./run_server.sh", "--prod"]