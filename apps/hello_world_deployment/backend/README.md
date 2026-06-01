# Backend — FastAPI Microservice

> FastAPI-based backend component for the Hello Deploy microservice architecture. Provides REST API endpoints with health checks, metrics, and service monitoring.

## 📋 Overview

| Component | Details |
|-----------|---------|
| Framework | FastAPI |
| Server | Uvicorn |
| Language | Python 3.10+ |
| Package Manager | uv |
| Port | 8000 (development), 8000 (Docker) |

---

## 🔌 API Endpoints

| Method | Route      | Description |
|--------|------------|-------------|
| GET    | `/`        | Hello World + environment info |
| GET    | `/ping`    | Ping counter (tracks invocation count) |
| GET    | `/health`  | Health check endpoint (used by LBs and CI/CD) |
| GET    | `/metrics` | AWS resource consumption metrics |
| GET    | `/docs`    | Interactive Swagger UI (OpenAPI) |

---

## 🚀 Development

### Prerequisites

- Python 3.10 or higher
- `uv` package manager (install via `pip install uv`)

### Installation

```bash
cd backend
uv sync
```

### Run Server

**Option 1: Using `run_server.sh` (Recommended)**

```bash
# Development mode (auto-reload on file changes)
./run_server.sh

# Production mode (no auto-reload)
./run_server.sh --prod

# Custom host/port
./run_server.sh --host 127.0.0.1 --port 9000

# View all options
./run_server.sh --help
```

**Option 2: Using environment variables**

```bash
UVICORN_PORT=9000 ./run_server.sh
UVICORN_LOG_LEVEL=debug ./run_server.sh
```

**Option 3: Directly with uv**

```bash
uv run uvicorn main:app --reload --port 8000
```

### Test Endpoints

Once running, visit:

- http://localhost:8000/ — Hello World
- http://localhost:8000/ping — Ping counter
- http://localhost:8000/health — Health check
- http://localhost:8000/metrics — Metrics
- http://localhost:8000/docs — Swagger UI

---

## 🐳 Docker

### Build Image

```bash
docker build -t hello-backend:latest .
```

### Run Container

```bash
# Development
docker run -p 8000:8000 -e UVICORN_LOG_LEVEL=debug hello-backend:latest

# Production
docker run -p 8000:8000 hello-backend:latest
```

### Health Check

```bash
docker exec <container-id> curl -f http://localhost:8000/health
```

---

## 📁 Project Structure

```
backend/
├── main.py                 # Application entry point
├── pyproject.toml          # Project metadata and dependencies
├── run_server.sh           # Server startup script
├── util.sh                 # Utility functions
├── build.sh                # Docker build script
├── Dockerfile              # Container definition
├── app/
│   ├── __init__.py
│   ├── schemas.py          # Pydantic models
│   ├── apis/               # API route handlers
│   │   ├── hello.py        # Hello World endpoint
│   │   ├── ping.py         # Ping counter endpoint
│   │   ├── health.py       # Health check endpoint
│   │   └── metrics.py      # Metrics endpoint
│   └── services/           # Business logic
│       └── metric_service.py
└── hello_deploy.egg-info/  # Package metadata
```

---

## 🔧 Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| FastAPI | >=0.104.0 | Web framework |
| Uvicorn[standard] | >=0.24.0 | ASGI server |
| boto3 | >=1.34.0 | AWS SDK (for metrics) |
| pytest | >=7.4.0 | Testing (dev only) |
| pytest-cov | >=4.1.0 | Coverage reporting (dev only) |

See [`pyproject.toml`](./pyproject.toml) for the full dependency list.

---

## 🏗️ Architecture

### Request Flow

```
HTTP Request
     ↓
FastAPI (main.app)
     ↓
Router Registration (hello, ping, health, metrics)
     ↓
API Handler
     ↓
Response
```

### CORS Configuration

Currently allows all origins (`*`). For production, configure in `main.py` or move to Nginx:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["yourdomain.com"],  # Specific domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📊 Metrics Endpoint

The `/metrics` endpoint integrates with AWS CloudWatch to provide:

- EC2 instance CPU utilization
- Memory usage trends
- Cost Explorer data (if available)

Requires IAM role with permissions on EC2 and Cost Explorer.

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Port already in use | Change port: `UVICORN_PORT=9000 ./run_server.sh` |
| Import errors | Ensure `uv sync` completed: `uv sync --force` |
| CORS errors | Verify CORS middleware in `main.py` |
| Health check fails | `curl -v http://localhost:8000/health` |
| Docker won't build | Check `Dockerfile` syntax: `docker build --no-cache .` |

---

## 📚 Related Resources

- [Main deployment README](../README.md)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [Python AsyncIO Guide](https://docs.python.org/3/library/asyncio.html)

