FROM python:3.13-slim

WORKDIR /app

# Copy project files
COPY pyproject.toml pyproject.toml
COPY main.py main.py

# Install dependencies
RUN pip install --no-cache-dir fastapi uvicorn[standard]

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://localhost:8000/health || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
