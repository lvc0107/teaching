# Lab1: Exploring NGINX Reverse Proxy Deployment on AWS

## Milestones

1. Over the hello world deployment (Lab0), improve IAM roles for EC2 with clearer permissions and cost explorer access.
   - Don't use credentials for EC2, use roles instead.
   - **Role for GitHub Actions (OIDC):** In this Lab1
   - **Role for EC2 instance** (pull from ECR, get metrics from CloudWatch and Cost Explorer): In this Lab1
   - **Role for EC2 hibernation:** In this Lab1
   - **Role for auto-scaling:** In this Lab1
   - **Role for monitoring/alerts:** In this Lab1
   - In future labs: backup/restore, logging, audit logging, incident response, compliance, disaster recovery, and other advanced roles.

2. Split backend into three apps to test reverse proxy policies:
   1. **Health service** — health checks
   2. **Resources service** — CPU, Memory, and other resource metrics
   3. **Load service** — LB policy experiments (round robin, least connections, IP hash, etc.)

3. Deploy 2 instances of each backend service, and use Nginx to load balance between them.

4. Create tests for several Nginx LB policies (round robin, least connections, IP hash, etc.)

5. Update frontend to show which backend instance served the request (for testing LB policies).

6. Apply stress tests to the LB and observe behavior under load.

7. Learn how to interpret CloudWatch metrics and use them to make decisions about scaling and cost optimization.

> The deployment is fully automated via GitHub Actions — see [`.github/workflows/exploring-nginx.yml`](../../.github/workflows/exploring-nginx.yml).

**Current stack:**
- Backend: FastAPI (3 services: health, resources, load)
- Frontend: Svelte
- Containerization: Docker
- Deployment: GitHub Actions, AWS ECR, AWS EC2
- Nginx reverse proxy (dockerized on EC2) with configurable LB policies

---

## 📡 Endpoints

### Health Service (port 8000)

| Method | Route     | Description                                   |
|--------|-----------|-----------------------------------------------|
| GET    | `/`       | Home                                          |
| GET    | `/docs`   | Returns how many times this endpoint was hit  |
| GET    | `/health` | Health check (used by GitHub Actions and LBs) |

### Resources Service (port 8001)

| Method | Route                    | Description                              |
|--------|--------------------------|------------------------------------------|
| GET    | `/api/resources/`        | EC2 resource metrics (CPU, memory, cost) |
| GET    | `/api/resources/docs`    | API docs (resources service)             |

### Load Service (port 8002)

| Method | Route                        | Description                      |
|--------|------------------------------|----------------------------------|
| GET    | `/api/load/experiments`      | List LB experiment metadata      |
| GET    | `/api/load/experiments/{id}` | Detail for a specific experiment |
| GET    | `/api/load/docs`             | API docs (load service)          |

---

## 🚀 Run Locally

### Docker Compose (recommended)

```bash
docker compose down
docker compose up --build
# After startup the Nginx reverse proxy is available at http://localhost:8080
```

### Backend Only (Development)

```bash
cd backend
```

**Option 1 — `run_servers.sh` (recommended)**

This script starts all three backend services (health on 8000, resources on 8001, load on 8002)
in development mode by default. It accepts flags to customize behavior:

```bash
# Development mode — auto-reload on file changes
./run_servers.sh

# Production mode — no auto-reload
./run_servers.sh --prod

# Custom host and base port
./run_servers.sh --host 127.0.0.1 --port 9000

# All options
./run_servers.sh --help
```

Environment variables can override defaults without passing flags:

```bash
# Override ports for all three services (comma-separated)
UVICORN_PORTS=8000,8001,8002 ./run_servers.sh

# Set log level
UVICORN_LOG_LEVEL=debug ./run_servers.sh

# Combine
UVICORN_PORTS=9000,9001,9002 UVICORN_LOG_LEVEL=debug ./run_servers.sh
```

**Option 2 — UV directly**

Start each service in a separate terminal:

```bash
uv sync

# Terminal 1 — Health service
uv run uvicorn health.main:app --reload --port 8000

# Terminal 2 — Resources service
uv run uvicorn resources.main:app --reload --port 8001

# Terminal 3 — Load service
uv run uvicorn load.main:app --reload --port 8002
```

**Open in browser once running (via Nginx at port 8080):**

#### Health Service

| URL                          | Description                   |
|------------------------------|-------------------------------|
| http://localhost:8080/       | Frontend SPA                  |
| http://localhost:8080/health | Health check (health service) |
| http://localhost:8080/docs   | API docs (health service)     |

#### Resources Service

| URL                                      | Description                      |
|------------------------------------------|----------------------------------|
| http://localhost:8080/api/resources/     | EC2 resource metrics             |
| http://localhost:8080/api/resources/docs | API docs (resources service)     |

#### Load Service

| URL                                        | Description              |
|--------------------------------------------|--------------------------|
| http://localhost:8080/api/load/experiments | Load experiment metadata |
| http://localhost:8080/api/load/docs        | API docs (load service)  |

### Frontend Only (Development)

```bash
cd frontend
npm install
npm run dev        # Runs on http://localhost:5173
npm run build      # Production build
```

---

## ☁️ AWS Setup (One-Time)

### 1. ECR Repositories

1.1. Create a cleanup policy to remove unused images from ECR repositories (avoids unnecessary storage costs):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ECRImageCleanup",
      "Effect": "Allow",
      "Action": [
        "ecr:BatchDeleteImage",
        "ecr:ListImages",
        "ecr:DescribeImages",
        "ecr:DescribeRepositories"
      ],
      "Resource": [
        "arn:aws:ecr:us-east-2:ACCOUNT_ID:repository/teaching/apps/exploring_nginx/*"
      ]
    }
  ]
}
```

1.2. Create new ECR repositories for this lab:

| Image    | ECR Repository path                      |
|----------|------------------------------------------|
| Backend  | `teaching/apps/exploring_nginx/backend`  |
| Frontend | `teaching/apps/exploring_nginx/frontend` |
| Nginx    | `teaching/apps/exploring_nginx/nginx`    |

### 2. IAM Roles

This lab uses three IAM roles. All three are required.

#### 2.1 GitHub Actions OIDC Role

**Purpose:** Allow GitHub Actions to assume a short-lived role via OIDC. No static credentials stored in GitHub Secrets.

**Trust policy** (replace `ACCOUNT_ID` and repo values):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::ACCOUNT_ID:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:YOUR_ORG/YOUR_REPO:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

**Permissions policy** (attach to the role):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ECRAuthAndCreate",
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken",
        "ecr:CreateRepository"
      ],
      "Resource": "*"
    },
    {
      "Sid": "ECRPushToRepositories",
      "Effect": "Allow",
      "Action": [
        "ecr:BatchCheckLayerAvailability",
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage",
        "ecr:PutImage",
        "ecr:InitiateLayerUpload",
        "ecr:UploadLayerPart",
        "ecr:CompleteLayerUpload",
        "ecr:DescribeRepositories",
        "ecr:ListImages"
      ],
      "Resource": [
        "arn:aws:ecr:us-east-2:ACCOUNT_ID:repository/teaching/apps/exploring_nginx/backend",
        "arn:aws:ecr:us-east-2:ACCOUNT_ID:repository/teaching/apps/exploring_nginx/frontend",
        "arn:aws:ecr:us-east-2:ACCOUNT_ID:repository/teaching/apps/exploring_nginx/nginx"
      ]
    },
    {
      "Sid": "EC2Describe",
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances",
        "ec2:DescribeAddresses",
        "ec2:DescribeSecurityGroups",
        "ssm:StartSession",
        "ssm:SendCommand"
      ],
      "Resource": "*"
    }
  ]
}
```

Store the role ARN in the repo secret `AWS_ROLE_TO_ASSUME`. The workflow uses `aws-actions/configure-aws-credentials@v4` with `role-to-assume` (OIDC) — no static `AWS_ACCESS_KEY_ID` or `AWS_SECRET_ACCESS_KEY` needed.

**Permission Details:**

| Permission                                                          | Used For              | Why                                                        |
|---------------------------------------------------------------------|-----------------------|------------------------------------------------------------|
| `ecr:GetAuthorizationToken`                                         | Docker login to ECR   | Required first step; authentication for all ECR operations |
| `ecr:CreateRepository`                                              | Auto-create ECR repos | Idempotent — safe to run every deployment                  |
| `ecr:BatchCheckLayerAvailability`                                   | Check layer cache     | Optimize builds; skip re-uploading unchanged layers        |
| `ecr:PutImage`                                                      | Push Docker image     | Store built image in ECR                                   |
| `ecr:InitiateLayerUpload`, `UploadLayerPart`, `CompleteLayerUpload` | Upload image layers   | Docker layer management                                    |
| `ecr:DescribeRepositories`                                          | List repos            | Verify credentials work; check repo exists                 |
| `ecr:ListImages`                                                    | List images in repo   | Fetch image tags/IDs for deployment                        |

> ⚠️ **Least Privilege:** This policy is restricted to the three ECR repositories for this lab. GitHub Actions cannot push to any other repo in the account.

#### 2.2 EC2 Instance Role (Metrics and ECR Pull)

**Purpose:** Allow the EC2 instance to pull Docker images from ECR and collect metrics for the dashboard. The instance assumes this role automatically — no credentials on disk.

1. Go to **IAM → Roles → Create role**
   - Trusted entity type: **AWS service**
   - Use case: **EC2**

2. Attach custom policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ECRPull",
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken",
        "ecr:BatchCheckLayerAvailability",
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage",
        "ecr:DescribeRepositories",
        "ecr:ListImages"
      ],
      "Resource": "*"
    },
    {
      "Sid": "EC2Metrics",
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances",
        "cloudwatch:GetMetricStatistics"
      ],
      "Resource": "*"
    },
    {
      "Sid": "CostExplorer",
      "Effect": "Allow",
      "Action": [
        "ce:GetCostAndUsage"
      ],
      "Resource": "*"
    }
  ]
}
```

**Role Permissions Breakdown:**

| Permission                       | Used By              | Purpose                                       |
|----------------------------------|----------------------|-----------------------------------------------|
| `ecr:GetAuthorizationToken`      | Docker daemon on EC2 | Generate short-lived token for pulling images |
| `ecr:BatchGetImage`              | Docker daemon        | Download image layers                         |
| `ecr:DescribeRepositories`       | Backend API          | Verify ECR repo exists, list metadata         |
| `ec2:DescribeInstances`          | Backend API          | Get instance state, type, launch time         |
| `cloudwatch:GetMetricStatistics` | Backend API          | Fetch CPU utilization from CloudWatch         |
| `ce:GetCostAndUsage`             | Backend API          | Query daily/monthly costs from Cost Explorer  |

> ℹ️ Cost Explorer API is only available in `us-east-1` regardless of where your resources live.

3. Name: `ec2-exploring-nginx-role`
4. Attach to instance: **EC2 → Instances → Actions → Security → Modify IAM instance profile**

#### 2.3 EC2 Hibernation Management Role

**Purpose:** Allow automation or an admin to start/stop/hibernate EC2 instances.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:StartInstances",
        "ec2:StopInstances",
        "ec2:DescribeInstances",
        "ec2:DescribeInstanceStatus",
        "ec2:ModifyInstanceAttribute"
      ],
      "Resource": "*"
    }
  ]
}
```

> Hibernation requires instance support and root volume encryption. See AWS docs on hibernation prerequisites.

### 3. Security Group (Keep from Lab0)

**Purpose:** Control inbound and outbound traffic to the EC2 instance.

#### Inbound Rules

| Rule  | Port | Protocol | Source                            | Reason                               |
|-------|------|----------|-----------------------------------|--------------------------------------|
| SSH   | 22   | TCP      | Your IP (e.g., `203.0.113.45/32`) | Administer the instance via terminal |
| HTTP  | 80   | TCP      | `0.0.0.0/0` (anywhere)            | Public web traffic to Nginx          |
| HTTPS | 443  | TCP      | `0.0.0.0/0` (anywhere)            | Encrypted web traffic (future)       |

**How to Set SSH Source:**
- **Most secure:** Your IP only → `203.0.113.45/32`
  - Find your IP: `curl https://checkip.amazonaws.com`
- **Less secure (dev only):** `0.0.0.0/0` — use key-based auth only; disable password auth

#### Outbound Rules (Default — Allow All)

| Destination | Protocol | Required For                                     |
|-------------|----------|--------------------------------------------------|
| `0.0.0.0/0` | All      | All outbound traffic (downloads, API calls, DNS) |

#### Ports NOT to Open Publicly

| Port | Service           | Why                                                          |
|------|-------------------|--------------------------------------------------------------|
| 3000 | Frontend          | Nginx proxies internally; no need for public access          |
| 8000 | Health service    | Nginx proxies internally                                     |
| 8001 | Resources service | Nginx proxies internally                                     |
| 8002 | Load service      | Nginx proxies internally                                     |
| 22   | SSH               | Open only to your IP, NOT to `0.0.0.0/0`                    |
| 3306 | MySQL             | If using RDS, security group controls access — not EC2 ports |

### 4. EC2 Instance Specifications & Metrics

#### Instance Options

| Resource         | t2.micro (Free Tier)                     | t3.small (Hibernation-capable) |
|------------------|------------------------------------------|-------------------------------|
| **vCPU**         | 1 vCPU                                   | 2 vCPU                        |
| **Memory (RAM)** | 1 GB                                     | 2 GB                          |
| **Network**      | Up to 5 Gbps (burst)                     | Up to 5 Gbps (burst)          |
| **Disk (EBS)**   | 8 GB (must be encrypted for hibernation) | 20 GB encrypted EBS           |
| **Hibernation**  | ❌ Not supported                          | ✅ Supported                   |
| **Cost**         | Free tier (750 h/mo)                     | ~$0.023/hr (~$16/mo)          |

> For stress testing with 6 backend containers (2 per service), t3.small or t3.medium is recommended. The t2.micro free tier is sufficient for basic validation but may struggle under load.

#### Available Metrics in Dashboard

The resources service's `/api/resources/` endpoint provides real-time monitoring for all three backend services:

```json
{
  "ec2_metrics": [
    {
      "instance_id": "i-0123456789abcdef0",
      "state": "running",
      "cpu_percent": 15.5,
      "services": {
        "health":    { "instances": 2, "healthy": 2 },
        "resources": { "instances": 2, "healthy": 2 },
        "load":      { "instances": 2, "healthy": 2 }
      }
    }
  ],
  "ecr_metrics": [
    { "repository_name": "teaching/apps/exploring_nginx/backend",  "image_count": 5 },
    { "repository_name": "teaching/apps/exploring_nginx/frontend", "image_count": 3 },
    { "repository_name": "teaching/apps/exploring_nginx/nginx",    "image_count": 3 }
  ],
  "cost_metrics": {
    "month_to_date_usd": 2.45,
    "today_usd": 0.15
  }
}
```

#### Key Metrics Explained

| Metric              | Source            | What It Measures                               | Collected By                                           |
|---------------------|-------------------|------------------------------------------------|--------------------------------------------------------|
| **CPU Utilization** | CloudWatch        | Percentage of CPU in use (0–100%)              | AWS automatically; backend fetches last 10 min average |
| **Memory Usage**    | CloudWatch Agent  | Not built-in; requires CloudWatch Agent on EC2 | Manual setup required                                  |
| **Network In/Out**  | CloudWatch        | Bytes received/sent over network               | AWS automatically                                      |
| **Disk Usage**      | System monitoring | EBS volume utilization; check with `df -h`     | SSH to instance; manual check                          |
| **Instance State**  | EC2 API           | `running`, `stopped`, `terminated`, etc.       | Resources service via `ec2:DescribeInstances`          |
| **Service Health**  | Internal          | Which of the 6 backend containers are healthy  | Resources service via Docker or health endpoints       |

#### How EC2 Metrics are Collected

1. **CloudWatch Metrics (AWS-collected):** CPU Utilization, Network In/Out, EBS volume metrics — all automatically enabled.
2. **Resources service collects via IAM role:**

```python
# From resources/metric_service.py
def get_ec2_metrics(self) -> list[EC2Metrics]:
    response = self.ec2_client.describe_instances()
    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            instance_id = instance["InstanceId"]
            state = instance["State"]["Name"]
            cpu_percent = self._get_cpu(instance_id)  # Fetches from CloudWatch
```

3. **To add Memory metrics:** Enable CloudWatch Agent on EC2:

```bash
wget https://s3.amazonaws.com/amazoncloudwatch-agent/amazon_linux/amd64/latest/amazon-cloudwatch-agent.rpm
rpm -U ./amazon-cloudwatch-agent.rpm

/opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config -m ec2 -s \
  -c file:/opt/aws/amazon-cloudwatch-agent/etc/config.json
```

#### Baseline Costs

| Component              | Free Tier           | After Free Tier  |
|------------------------|---------------------|------------------|
| **EC2 t2.micro**       | 750 hours/month     | ~$9/month        |
| **EBS 8GB**            | 30 GB/month storage | ~$0.80/month     |
| **CloudWatch Metrics** | Included w/ EC2     | Minimal (~$0.10) |
| **Data Transfer Out**  | 1 GB/month          | $0.09 per GB     |
| **Total (free tier)**  | Free                | ~$10/month       |

---

## 🔐 Required GitHub Secrets

Configure in **Repo → Settings → Environments → DEV → Secrets**:

| Secret                  | Value                                                      |
|-------------------------|------------------------------------------------------------|
| `AWS_ROLE_TO_ASSUME`    | ARN of the GitHub Actions OIDC role (replaces static keys) |
| `EC2_HOST`              | Public IP or DNS of the EC2 instance                       |
| `EC2_USER`              | SSH username (default: `ec2-user` for Amazon Linux 2023)   |
| `EC2_SSH_KEY`           | Full contents of the `.pem` file                           |
| `EC2_HOST_HIBERNATE`    | Public IP/DNS of the hibernation-capable EC2 instance      |
| `EC2_USER_HIBERNATE`    | SSH username for the hibernation-capable instance          |
| `EC2_SSH_KEY_HIBERNATE` | SSH private key for the hibernation-capable instance       |

> `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` are **no longer needed** — the workflow uses OIDC via `AWS_ROLE_TO_ASSUME`.

**Environment variable:**

| Variable     | Value                        |
|--------------|------------------------------|
| `AWS_REGION` | `us-east-2` (or your region) |

### Hibernation Credentials

The workflow manages two sets of EC2 credentials:

1. **Primary credentials** (`EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`) — point to the main deployment EC2 instance.
2. **Hibernation credentials** (`EC2_HOST_HIBERNATE`, `EC2_USER_HIBERNATE`, `EC2_SSH_KEY_HIBERNATE`) — if set, the workflow uses these instead. Allows targeting a hibernation-capable instance without editing the workflow.

**Behavior:**
- If `EC2_HOST_HIBERNATE` is set, the workflow uses `EC2_HOST_HIBERNATE`, `EC2_USER_HIBERNATE`, and `EC2_SSH_KEY_HIBERNATE`.
- If any hibernation credential is not set, the workflow falls back to the corresponding primary credential.

**Prerequisites for hibernation:**
- Root volume must be an encrypted EBS volume.
- Instance type must support hibernation (most general-purpose types do; check AWS docs).
- AMI must be compatible (Amazon Linux 2/2023 are typical).
- Enable hibernation at launch: `--hibernation-options Configured=true`.

> `ECR_REPO_BACKEND`, `ECR_REPO_FRONTEND`, `ECR_REPO_NGINX`, `CONTAINER_BACKEND`, `CONTAINER_FRONTEND`, and `CONTAINER_NGINX` are configured directly in the workflow file and do not need to be stored as secrets.

---

## 🔄 GitHub Actions Workflow

The complete deployment pipeline is defined in [`.github/workflows/exploring-nginx.yml`](../../.github/workflows/exploring-nginx.yml).

### Triggers

| Event               | Branch | Paths filtered                                                     |
|---------------------|--------|--------------------------------------------------------------------|
| `push`              | `main` | `apps/exploring_nginx/**`, `.github/workflows/exploring-nginx.yml` |
| `pull_request`      | `main` | `apps/exploring_nginx/**`, `.github/workflows/exploring-nginx.yml` |
| `workflow_dispatch` | —      | Manual trigger                                                     |

> Only changes inside this app trigger this workflow. Other apps in the monorepo are unaffected.

### Pipeline Steps

| # | Step                              | Where it runs        |
|---|-----------------------------------|----------------------|
| 1 | Checkout                          | Runner               |
| 2 | Configure AWS credentials (OIDC)  | Runner               |
| 3 | Test AWS credentials              | Runner               |
| 4 | Login to Amazon ECR               | Runner               |
| 5 | Ensure ECR repositories exist     | Runner → AWS API     |
| 6 | Build & Push Docker images        | Runner → ECR         |
| 7 | Ensure Docker is installed on EC2 | Runner → EC2 via SSH |
| 8 | Deploy on EC2 via SSH             | Runner → EC2 via SSH |
| 9 | Create GitHub Release             | Runner → GitHub API  |

### How the Runner Authenticates with AWS (OIDC)

When the workflow triggers, GitHub spins up a fresh ephemeral Ubuntu VM. Instead of long-lived static keys, this lab uses **OIDC** — GitHub mints a short-lived token and the runner exchanges it for temporary AWS credentials:

```yaml
- name: Configure AWS credentials
  uses: aws-actions/configure-aws-credentials@v4
  with:
    role-to-assume: ${{ secrets.AWS_ROLE_TO_ASSUME }}
    aws-region: ${{ env.AWS_REGION }}
    mask-aws-account-id: "true"
```

```
GitHub OIDC token (ephemeral)
        │
        ▼
aws-actions/configure-aws-credentials
        │  exchanges token → temporary STS credentials
        ▼
Runner environment (ephemeral VM)
        │
        ├── aws ecr describe-repositories
        ├── aws ecr create-repository
        └── aws ecr get-login-password
        ▼
AWS API
```

No static credentials are stored anywhere. When the job finishes, the VM and the temporary credentials are both gone.

**ECR Docker login** is a separate step — ECR uses short-lived tokens (valid 12 hours) that Docker understands:

```yaml
- name: Login to Amazon ECR
  uses: aws-actions/amazon-ecr-login@v2
```

After this step, both `aws` and `docker` are fully authenticated for the rest of the job.

### Deployment Architecture on EC2

All containers run inside a single Docker network (`investigating-nginx-network`). The three backend services each run as two containers for load balancing. Only Nginx exposes port `80` to the host.

```
┌──────────────────────────────────────────────────────────────────┐
│                          EC2 Instance                            │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │            Docker Network: investigating-nginx-network     │  │
│  │                                                            │  │
│  │   ┌───────────┐        ┌────────────────┐                 │  │
│  │   │   Nginx   │───────▶│ frontend:3000  │                 │  │
│  │   │  (p: 80)  │        └────────────────┘                 │  │
│  │   └─────┬─────┘                                           │  │
│  │         │                                                  │  │
│  │         ├──── /health ──────────▶ ┌──────────────────┐   │  │
│  │         │       round-robin       │ health-1:8000    │   │  │
│  │         │                         │ health-2:8000    │   │  │
│  │         │                         └──────────────────┘   │  │
│  │         │                                                  │  │
│  │         ├──── /api/resources/ ───▶ ┌──────────────────┐  │  │
│  │         │       least_conn         │ resources-1:8001  │  │  │
│  │         │                          │ resources-2:8001  │  │  │
│  │         │                          └──────────────────┘  │  │
│  │         │                                                  │  │
│  │         └──── /api/load/ ─────────▶ ┌──────────────────┐ │  │
│  │                 ip_hash              │ load-1:8002      │ │  │
│  │                                      │ load-2:8002      │ │  │
│  │                                      └──────────────────┘ │  │
│  └────────────────────────────────────────────────────────────┘  │
│                              │                                    │
│                              ▼                                    │
│                       Internet (80/443)                           │
└──────────────────────────────────────────────────────────────────┘
```

Since all containers share `investigating-nginx-network`, Nginx uses container names as hostnames (e.g. `http://health-1:8000/`). Docker's internal DNS resolves these automatically — no hardcoded IPs needed.

---

## 🌐 Nginx Reverse Proxy

Nginx runs as a Docker container (built from `./nginx/Dockerfile`) and is deployed automatically by the workflow.

The full proxy configuration lives in [`./nginx/nginx.conf`](./nginx/nginx.conf). The routing summary is:

| Route              | Upstream group      | LB Policy   | Backends                                    |
|--------------------|---------------------|-------------|---------------------------------------------|
| `/health`          | `health_service`    | round-robin | `health-1:8000`, `health-2:8000`            |
| `/api/resources/`  | `resources_service` | least_conn  | `resources-1:8001`, `resources-2:8001`      |
| `/api/load/`       | `load_service`      | ip_hash     | `load-1:8002`, `load-2:8002`                |
| `/`                | —                   | —           | `frontend:3000`                             |

> `X-Served-By` (`$upstream_addr`) is forwarded to responses so the frontend can display which backend instance handled each request — useful for verifying LB policy behavior.

---

## 🔍 Troubleshooting

*To be completed during the lab.*

---

## ✅ Lessons Learned

### How Nginx Works as a Reverse Proxy

The core purpose of this lab was understanding Nginx not as a static file server but as a **reverse proxy and load balancer**. Key concepts investigated:

- **`upstream` blocks:** Nginx groups backend instances into named upstream pools. Each pool has an independent LB policy — `round-robin` (default), `least_conn`, or `ip_hash`. Changing the policy is a single keyword in the config; the `location` block that routes to that upstream doesn't change at all.

- **`location` blocks and `proxy_pass`:** A `location` block matches a URL prefix and hands off the request to an upstream. Because upstreams are named, the same location block works regardless of how many instances are behind it.

- **Worker processes and the event loop:** Nginx uses a small, fixed number of worker processes (typically one per CPU core) and handles thousands of concurrent connections inside each worker via an event loop — no thread-per-connection overhead. This is why Nginx can absorb large bursts cheaply before traffic even reaches the FastAPI backends.

- **Health checks and passive failure detection:** Nginx marks an upstream server as unavailable after a configurable number of failed requests (`max_fails`, `fail_timeout`). Traffic is automatically rerouted to the remaining healthy instances without restarting Nginx.

- **LB policy trade-offs observed in testing:**
  - `round-robin` distributes evenly by request count — good baseline, but ignores request duration.
  - `least_conn` routes new requests to whichever instance has fewest active connections — better for workloads with variable response times.
  - `ip_hash` pins a client IP to the same upstream — useful for session affinity, but skews distribution if client IPs are not diverse.

- **`X-Served-By` header for observability:** Forwarding `$upstream_addr` as a response header gave the frontend a direct signal of which container handled each request. This made LB policy behavior visible without any backend instrumentation.

- **Container DNS as upstream hostnames:** Defining upstreams by container name (`health-1`, `health-2`) instead of IPs lets Docker's internal DNS handle address resolution. Instances can restart and get new IPs without touching `nginx.conf`.

### IAM and Authentication

- **OIDC over static keys:** Replacing `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` with OIDC eliminates the risk of long-lived credentials leaking. The setup — one OIDC provider registration and one trust policy — is a one-time cost; every subsequent deployment is credential-free on the GitHub side.

- **IAM role per concern:** Keeping the GitHub Actions role, the EC2 instance role, and the hibernation role separate makes it straightforward to audit each principal's permissions and tighten them without touching unrelated workflows.

- **Cost Explorer region quirk:** The `ce:GetCostAndUsage` API is only available in `us-east-1` — even when EC2 and ECR live in `us-east-2`. The boto3 client for Cost Explorer must be initialized with `region_name="us-east-1"` explicitly.

### Docker Networking

- **Docker internal DNS:** Container names resolve automatically within a shared network. `proxy_pass http://health-1:8000` works because Docker resolves `health-1` to the container's internal IP — no `/etc/hosts` entries or hardcoded addresses needed.

- **Single exposed port:** Only Nginx publishes port `80` to the host. All backend and frontend containers communicate exclusively through the Docker network, which reduces the EC2 security group surface to a minimum.