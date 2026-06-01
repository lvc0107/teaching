FROM python:3.13-slim

WORKDIR /app

# Copy project files
COPY pyproject.toml pyproject.toml
COPY main.py main.py
COPY app/ app/
COPY run_server.sh run_server.sh

# Install dependencies
RUN pip install --no-cache-dir fastapi uvicorn[standard]

# Make script executable
RUN chmod +x run_server.sh

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://localhost:8000/health || exit 1

# Use run_server.sh instead of direct uvicorn command
CMD ["./run_server.sh", "--prod"]