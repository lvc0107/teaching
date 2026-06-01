FROM python:3.13-slim

WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Install curl for health checks
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

# Copy dependency files first (layer caching)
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
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["./run_server.sh", "--prod"]