# Backend — FastAPI Microservice

> FastAPI-based backend component for the Hello Deploy microservice architecture. Provides REST API endpoints with health checks, metrics, and service monitoring.

## 📋 Overview

This backend has been split into three small FastAPI microservices (all built from the same codebase) to demonstrate lightweight separation of concerns:

| Service | Purpose | Internal Port |
|---------|---------|---------------|
| health  | Health check + docs (Swagger UI) | 8000 |
| resources | CPU, memory, network metrics for EC2 instances | 8001 |
| load    | Load-balancing experiments & results | 8002 |

All services are built from the `backend/` directory and the Docker image entrypoint picks which module to run via the `UVICORN_MODULE` env var (see `run_server.sh`).

---

## 🔌 API Endpoints (by microservice)

Health service (port 8000):

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/health` | Health check endpoint (used by LBs and CI/CD) |
| GET | `/ping` | Ping counter (tracks invocation count) |
| GET | `/docs` | Interactive Swagger UI (OpenAPI) |

Resources service (port 8001):

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/resources/` | Resource dashboard: CPU, memory, network for EC2 instances |

Load experiments service (port 8002):

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/load/experiments` | Describe configured load experiments and statuses |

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

## 🐳 Containers & Compose

The project provides Dockerfile definitions for the individual microservices (under `backend/{health,resources,load}`), however image creation should be driven by your deployment tooling or Docker Compose rather than ad-hoc `docker build` commands.

Recommended approaches:

- Use Docker Compose to build and run services together during development: `docker compose up --build`.
- In CI/CD or production, build images with your pipeline (for example the workflow that pushes to ECR) or pull pre-built images by reference in `docker-compose.yml`.

Per-service Dockerfiles are still present for reference and for image authoring by your build pipeline, but explicit `docker build` commands are omitted from this README to encourage using `docker compose` or your CI system.

Health check (when container is running):

```bash
curl -f http://localhost:8000/health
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

The `/metrics` endpoint aggregates AWS metrics for real-time monitoring and dashboard display.

**Endpoint:** `GET /metrics`

**Response:**

```json
{
  "ec2_metrics": [
    {
      "instance_id": "i-0123456789abcdef0",
      "state": "running",
      "cpu_percent": 15.5
    }
  ],
  "ecr_metrics": [
    {
      "repository_name": "teaching/apps/hello_world/backend",
      "image_count": 5
    },
    {
      "repository_name": "teaching/apps/hello_world/frontend",
      "image_count": 3
    }
  ],
  "cost_metrics": {
    "month_to_date_usd": 2.45,
    "today_usd": 0.15
  }
}
```

### EC2 Metrics

| Field | Description | Range |
|-------|-------------|-------|
| `instance_id` | AWS instance identifier | e.g., `i-0123...` |
| `state` | Instance state | `running`, `stopped`, `terminated` |
| `cpu_percent` | Average CPU utilization (last 10 min) | 0-100% |

**Interpreting CPU Usage (t2.micro):**

- **0-5%:** Idle server; minimal traffic
- **5-20%:** Light load; normal operation
- **20-50%:** Medium load; processing active
- **50-100%:** Heavy load; approaching capacity limits
- **100%:** Saturated; using CPU credits (t2 burst)

### ECR (Image Repository) Metrics

| Field | Description |
|-------|-------------|
| `repository_name` | ECR repository path |
| `image_count` | Number of tagged Docker images |

**What is Image Count?**

- Each `docker push` with a tag creates a new image entry
- Example: If you pushed `v1.0`, `v1.1`, `v1.2`, and `latest` → image_count = 4
- Layers are shared between similar images (efficient storage)
- Storage cost = unique layer bytes, NOT linear with image_count

**Cleanup old images to save ECR storage:**

```bash
# Keep only last 10 images
aws ecr batch-delete-image \
  --repository-name backend \
  --image-ids $(aws ecr describe-images --repository-name backend \
    --query 'sort_by(imageDetails,& imagePushedAt)[:-10].imageIds[]' \
    --output text)
```

### Cost Explorer Metrics

| Field | Description | Notes |
|-------|-------------|-------|
| `month_to_date_usd` | Total spend from 1st to today | Includes all AWS services |
| `today_usd` | Yesterday's actual cost | ~24hr delay from Cost Explorer |

**Cost Breakdown (typical t2.micro):**

- EC2 instance: $9/month
- EBS storage (8GB): $0.80/month
- Data transfer: $0.09/GB (varies)
- **Total:** $10-15/month after free tier

> ⚠️ Note: Cost Explorer API only available in `us-east-1` region and has ~24-hour delay. `today_usd` shows yesterday's cost.

### IAM Permissions Required

The EC2 instance's IAM role must have:

```json
{
  "Effect": "Allow",
  "Action": [
    "ec2:DescribeInstances",
    "cloudwatch:GetMetricStatistics",
    "ecr:DescribeRepositories",
    "ecr:ListImages",
    "ce:GetCostAndUsage"
  ],
  "Resource": "*"
}
```

### Implementation

The metrics are collected from [`app/services/metric_service.py`](./app/services/metric_service.py):

```python
# This is called by the /metrics endpoint
service = AWSDashboardService()
ec2_data = service.get_ec2_metrics()        # From EC2 API + CloudWatch
ecr_data = service.get_ecr_metrics()        # From ECR API
cost_data = service.get_cost_metrics()      # From Cost Explorer API
```

Detailed inline documentation in `metric_service.py` explains each metric type and what to expect.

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

