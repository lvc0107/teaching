FROM python:3.13-slim AS build
WORKDIR /src

# Copy project into build stage
COPY pyproject.toml uv.lock ./
COPY main_load.py ./
COPY app/ app/
COPY run_server_load.sh ./

FROM python:3.13-slim AS runtime
WORKDIR /app

# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy app code
COPY --from=build /src /app

# Install dependencies
RUN uv pip install --system .

# Install curl for healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

RUN chmod +x ./run_server_load.sh

EXPOSE 8002

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD curl -f http://localhost:8002/api/load/experiments || exit 1

CMD ["./run_server_load.sh", "--prod"]

