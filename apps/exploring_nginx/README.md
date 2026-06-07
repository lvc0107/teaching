# Lab1: Exploring NGINX Reverse Proxy Deployment on AWS

# Milestones:

    1. Over the hello world deployment (Lab0), Improve IAM roles for EC2 with clearer permissions and cost explorer access.
        Don't use credentials for EC2, use roles instead.
        role for github action: In this Lab1
        role for EC2 instance to pull from ECR and get metrics from CloudWatch and Cost Explorer:: In this Lab1
        role for hibernate EC2 instance when not in use (optional): In this Lab1
        role for auto-scaling (optional): In this Lab1
        role for monitoring/alerts (optional): In this Lab1

        In future labs (not in Lab1):
        role for backup/restore (optional)
        role for logging (optional)
        role for audit logging (optional)
        role for incident response (optional)
        role for compliance reporting (optional)
        role for disaster recovery (optional)
        role for data analytics (optional)
        role for machine learning (optional)
        role for serverless functions (optional)
        role for database access (optional)
        role for CDN access (optional)
        role for DNS management (optional)
        role for cost optimization (optional)
        role for performance optimization (optional)
        role for scaling policies (optional)
        role for deployment automation (optional)
        role for infrastructure as code (optional)
        role for multi-account management (optional)
        role for cross-region replication (optional)
        role for compliance automation (optional)
        role for access control (optional)
        
        Authentication:
        role for identity federation (optional)
        role for single sign-on (optional)
        role for multi-factor authentication (optional)
        
        Security:
        role for security hardening (optional)
        role for security monitoring (optional)
        role for incident response (optional)
        role for vulnerability scanning (optional)
        role for penetration testing (optional)
        role for security training (optional)
        role for security awareness (optional)
        role for security policies (optional)
        role for security standards (optional)
        role for security frameworks (optional)
        role for security certifications (optional)
        role for security best practices (optional)
        role for security compliance (optional)
        role for security governance (optional)
        role for security risk management (optional)
        role for security incident management (optional)
        role for security operations (optional)
        role for security architecture (optional)
        role for security design (optional)
        role for security implementation (optional)
        role for security testing (optional)
        role for security validation (optional)
        role for security verification (optional)
        role for security documentation (optional)
        role for security reporting (optional)
        role for security metrics (optional)
        role for security KPIs (optional)
        role for security dashboards (optional)
        role for security alerts (optional)
        role for security notifications (optional)
        role for security automation (optional)
        role for security orchestration (optional)
        role for security incident response (optional)
        role for security incident management (optional)
        role for security threat intelligence (optional)
        role for security vulnerability management (optional)
        role for security patch management (optional)
        role for security configuration management (optional)
        role for security change management (optional)
        role for security access management (optional)
        role for security identity management (optional)
        role for security secret management (optional)
        role for secret management (optional)
        role for security key management (optional)
        role for key management (optional)
        role for security certificate management (optional)
        role for security compliance management (optional)
        role for security audit management (optional)
        role for security audits (optional)

    2. Split backend in three apps. In order to test reverse proxy policies
        1. for Health checks
        2. for CPU, Memory, etc Metrics (resouces monitoring)
        3. for LB policies (round robin, least connections, ip hash, etc)
    3. Deploy 2 instances for each app, and use nginx to load balance between them.
    4. Create test for several Nginx  LB policies (round robin, least connections, ip hash, etc)
    5. Update frontend to show which backend instance served the request (for testing LB policies)
    6. Try to apply stress test to the LB and see how it behaves under load.
    7. Learn how to interpret the metrics in CloudWatch and use them to make decisions about scaling, cost optimization, etc.

> The deployment is fully automated via GitHub Actions — see [
.github/workflows/exploring-nginx.yml`](../../.github/workflows/exploring-nginx.yml).

Current stack for this project:

- Backend: FastAPI
- Frontend: Svelte
- Containerization: Docker
- Deployment: GitHub Actions, AWS ECR, AWS EC2
- Nginx reverse proxy dockerized on EC2

---

## 📡 Endpoints

| Method | Route      | Description                                      |
|--------|------------|--------------------------------------------------|
| GET    | `/`        | Hello World + environment info                   |
| GET    | `/ping`    | Returns how many times this endpoint was invoked |
| GET    | `/health`  | Health check (used by GitHub Actions and LBs)    |
| GET    | `/metrics` | metrics about consume of AWS resources           |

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

**Option 1 — `run_server.sh` (recommended)**

```bash
# Development mode — auto-reload on file changes
./run_server.sh

# Production mode — no auto-reload
./run_server.sh --prod

# Custom host/port
./run_server.sh --host 127.0.0.1 --port 9000

# All options
./run_server.sh --help
```

Environment variables can override defaults without passing flags:

# TODO now we have 3 apps in the backend

```bash
UVICORN_PORT=9000 ./run_server.sh
UVICORN_LOG_LEVEL=debug ./run_server.sh
```

**Option 2 — UV directly**

```bash
uv sync
uv run uvicorn main:app --reload --port 8000
```

**Open in browser once running (via Nginx at port 8080):**

| URL | Description |
|-----|-------------|
| http://localhost:8080/ | Frontend SPA |
| http://localhost:8080/health | Health check (health service) |
| http://localhost:8080/docs | API docs (health service) |
| http://localhost:8080/api/resources/ | EC2 resource metrics (resources service) |
| http://localhost:8080/api/load/experiments | Load experiment metadata (load service) |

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

1.1 Create a new policy to clean unused images in ECR repositories. This is important to avoid unnecessary storage costs
and keep the repositories organized.:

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
        "ecr:DescribeRepositories"
      ],
      "Resource": "*",
      "Description": "Allow GitHub Actions to clean up old images in ECR repositories"
    }
  ]
}
```

1.2. Create new ECR repositories for this lab

| Image    | ECR Repository path                      |
|----------|------------------------------------------|
| Backend  | `teaching/apps/exploring_nginx/backend`  |
| Frontend | `teaching/apps/exploring_nginx/frontend` |
| Nginx    | `teaching/apps/exploring_nginx/nginx`    |

### 2. Create IAM Roles

**Purpose:** Allow GitHub Actions runner to authenticate with AWS and manage ECR repositories.

1. Go to **IAM → Roles → Create role**
    - Trusted entity: `GitHub Actions`
    - Name: `github-actions-role`
    - Uncheck "Provide user access to the AWS Management Console"
    - This is a programmatic user (CLI/API only, no console access)

2. Attach a custom policy (or create inline policy):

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
      "Resource": "*",
      "Description": "Allow GitHub Actions to authenticate with ECR and create repositories"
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
        "arn:aws:ecr:us-east-2:099554283130:repository/teaching/apps/hello_world/backend",
        "arn:aws:ecr:us-east-2:099554283130:repository/teaching/apps/hello_world/frontend",
        "arn:aws:ecr:us-east-2:099554283130:repository/teaching/apps/hello_world/nginx"
      ],
      "Description": "Allow pushing Docker images to specific ECR repositories"
    }
  ]
}
```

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

> ⚠️ **Least Privilege:** This policy is restricted to specific ECR repositories (ARNs). GitHub Actions can only push to
> these three repos, not any other repos in the account.

### 3. Create IAM Role for EC2

**Purpose:** Allow the EC2 instance to pull Docker images from ECR and collect metrics for the dashboard.

1. Go to **IAM → Roles → Create role**
    - Service: **EC2**
    - Trust entity: **EC2** (the service that will assume this role)
    - Attach custom policy:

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
      "Resource": "*",
      "Description": "Allow EC2 to pull Docker images from ECR"
    },
    {
      "Sid": "EC2Metrics",
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances",
        "cloudwatch:GetMetricStatistics"
      ],
      "Resource": "*",
      "Description": "Allow EC2 instance to fetch its own metrics (CPU, memory status from CloudWatch)"
    },
    {
      "Sid": "CostExplorer",
      "Effect": "Allow",
      "Action": [
        "ce:GetCostAndUsage"
      ],
      "Resource": "*",
      "Description": "Allow backend to query daily and monthly cost data for the dashboard"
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

> ℹ️ Note: Cost Explorer API is only available in `us-east-1` region, regardless of where resources live.

2. Name: `ec2-hello-deploy-role`
3. Attach to instance: **EC2 → Instances → Actions → Security → Modify IAM instance profile**
    - Instance profile allows the EC2 instance to assume the role and use these permissions

### 3. Keep Security Group from lab0

**Purpose:** Control what traffic can reach the EC2 instance (inbound) and outbound communication.

#### Inbound Rules

| Rule  | Port | Protocol | Source                            | Reason                               |
|-------|------|----------|-----------------------------------|--------------------------------------|
| SSH   | 22   | TCP      | Your IP (e.g., `203.0.113.45/32`) | Administer the instance via terminal |
| HTTP  | 80   | TCP      | `0.0.0.0/0` (anywhere)            | Public web traffic to Nginx          |
| HTTPS | 443  | TCP      | `0.0.0.0/0` (anywhere)            | Encrypted web traffic (future)       |

**How to Set SSH Source:**

- **Most secure:** Your IP only → `203.0.113.45/32` (replace with your IP)
    - Find your IP: `curl https://checkip.amazonaws.com`
    - CIDR `/32` means single IP address

- **Less secure (dev only):** `0.0.0.0/0` (anyone on the internet)
    - Useful for dynamic IPs but risky — SSH exposed to password guessing attacks
    - Use key-based auth only; disable password auth

#### Outbound Rules (Default — Allow All)

| Destination | Protocol | Required For                                     |
|-------------|----------|--------------------------------------------------|
| `0.0.0.0/0` | All      | All outbound traffic (downloads, API calls, DNS) |

Typically unchanged. Needed for:

- Docker image pulls from ECR
- Package downloads (yum install, npm install)
- DNS resolution
- CloudWatch metrics publishing

#### Inbound Rules NOT to Open

❌ **Do NOT open these ports:**

| Port | Service     | Why                                                 |
|------|-------------|-----------------------------------------------------|
| 3000 | Frontend    | Nginx proxies internally; no need for public access |
| 8000 | Backend API | Nginx proxies internally; no need for public access |
| 22   | SSH         | But DO open to your IP, NOT to `0.0.0.0/0`          |
| 3306 | MySQL       | If using RDS, security group controls; not EC2      |

#### How to Create Security Group

1. Go to **EC2 → Security Groups → Create security group**
2. Name: `hello-deploy-sg`
3. Description: "Security group for Hello Deploy EC2 instance"
4. VPC: Default VPC
5. Add inbound rules (click "Add rule" for each):
    - SSH from your IP
    - HTTP from 0.0.0.0/0
    - HTTPS from 0.0.0.0/0
6. Outbound: Leave default (allow all)
7. Attach to EC2 instance during launch, or after: **EC2 → Instance → Actions → Security → Modify security groups**

> **Note:** Ports 3000 and 8000 are **not** exposed publicly. Nginx proxies traffic internally via the Docker network (
`hello-network`).

### 6. EC2 Instance Specifications & Metrics

#### t2.micro Instance (Free Tier)

| Resource         | Specification         | Notes                                               |
|------------------|-----------------------|-----------------------------------------------------|
| **vCPU**         | 1 vCPU                | Single-threaded; good for light workloads           |
| **Memory (RAM)** | 1 GB                  | Total system memory                                 |
| **Network**      | Up to 5 Gbps          | Shared capacity; bursty network                     |
| **Disk (EBS)**   | 8 GB (default)        | Root volume; not included in free tier after 1 year |
| **Processors**   | 2.4-3.3 GHz Intel/AMD | Variable (shared with other instances)              |

#### Available Metrics in Dashboard

The backend's `/metrics` endpoint provides real-time monitoring:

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
    }
  ],
  "cost_metrics": {
    "month_to_date_usd": 2.45,
    "today_usd": 0.15
  }
}
```

#### Key Metrics Explained

| Metric              | Source            | What It Measures                                   | Collected By                                           |
|---------------------|-------------------|----------------------------------------------------|--------------------------------------------------------|
| **CPU Utilization** | CloudWatch        | Percentage of CPU in use (0-100%)                  | AWS automatically; backend fetches last 10 min average |
| **Memory Usage**    | System monitoring | Not directly from CloudWatch; use CloudWatch agent | Manual setup required (not in baseline)                |
| **Network In/Out**  | CloudWatch        | Bytes received/sent over network                   | AWS automatically; useful for traffic analysis         |
| **Disk Usage**      | System monitoring | EBS volume utilization; check with `df -h`         | SSH to instance; manual check                          |
| **Instance State**  | EC2 API           | `running`, `stopped`, `terminated`, etc.           | Backend fetches via `ec2:DescribeInstances`            |

#### How EC2 Metrics are Collected

1. **CloudWatch Metrics (AWS-collected):**
    - CPU Utilization — automatically enabled
    - Network In/Out — automatically enabled
    - EBS volume metrics — automatically enabled

2. **Backend collects these via IAM role:**

```python
# From metric_service.py
def get_ec2_metrics(self) -> list[EC2Metrics]:
    response = self.ec2_client.describe_instances()

    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            instance_id = instance["InstanceId"]
            state = instance["State"]["Name"]
            cpu_percent = self._get_cpu(instance_id)  # Fetches from CloudWatch
```

3. **To add Memory metrics:**

   Enable **CloudWatch Agent** on EC2 (optional):

   ```bash
   # SSH into instance
   wget https://s3.amazonaws.com/amazoncloudwatch-agent/amazon_linux/amd64/latest/amazon-cloudwatch-agent.rpm
   rpm -U ./amazon-cloudwatch-agent.rpm
   
   # Configure and start agent
   /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
     -a fetch-config \
     -m ec2 \
     -s \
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

| Secret                  | Value                                |
|-------------------------|--------------------------------------|
| `AWS_ACCESS_KEY_ID`     | From IAM user `github-actions`       |
| `AWS_SECRET_ACCESS_KEY` | From IAM user `github-actions`       |
| `EC2_HOST`              | Public IP or DNS of the EC2 instance |
| `EC2_USER`              | `ec2-user` (Amazon Linux 2023)       |
| `EC2_SSH_KEY`           | Full contents of the `.pem` file     |

**Environment variable:**

| Variable     | Value                        |
|--------------|------------------------------|
| `AWS_REGION` | `us-east-2` (or your region) |

> `ECR_REPO_BACKEND`, `ECR_REPO_FRONTEND`, `ECR_REPO_NGINX`, `CONTAINER_BACKEND`, `CONTAINER_FRONTEND`, and
`CONTAINER_NGINX` are configured directly in the workflow file and do not need to be stored as secrets.

---

## 🔄 GitHub Actions Workflow

The complete deployment pipeline is defined in [
`.github/workflows/deploy-hello-world.yml`](.github/workflows/deploy-hello-world.yml).

### Triggers

| Event               | Branch | Paths filtered                                                               |
|---------------------|--------|------------------------------------------------------------------------------|
| `push`              | `main` | `apps/hello_world_deployment/**`, `.github/workflows/deploy-hello-world.yml` |
| `pull_request`      | `main` | `apps/hello_world_deployment/**`, `.github/workflows/deploy-hello-world.yml` |
| `workflow_dispatch` | —      | Manual trigger                                                               |

> Only changes inside this app trigger this workflow. Other apps in the monorepo are unaffected.

### Pipeline Steps

| # | Step                              | Where it runs        |
|---|-----------------------------------|----------------------|
| 1 | Checkout                          | Runner               |
| 2 | Configure AWS credentials         | Runner               |
| 3 | Test AWS credentials              | Runner               |
| 4 | Login to Amazon ECR               | Runner               |
| 5 | Ensure ECR repositories exist     | Runner → AWS API     |
| 6 | Build & Push Docker images        | Runner → ECR         |
| 7 | Ensure Docker is installed on EC2 | Runner → EC2 via SSH |
| 8 | Deploy on EC2 via SSH             | Runner → EC2 via SSH |
| 9 | Create GitHub Release             | Runner → GitHub API  |

### How the Runner Uses the AWS CLI

When the workflow triggers, GitHub spins up a **fresh ephemeral Ubuntu VM** called a **runner**. GitHub-hosted runners
come with the **AWS CLI pre-installed** — no setup step is needed.

Having the binary is not enough: the CLI also needs credentials to talk to AWS. This is solved in two steps:

**Step 1 — Store secrets in GitHub**

In **Settings → Environments → DEV → Secrets**, store the `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` from the
`github-actions` IAM user. These are encrypted at rest and never exposed in logs.

**Step 2 — Inject credentials into the runner**

```yaml
- name: Configure AWS credentials
  uses: aws-actions/configure-aws-credentials@v4
  with:
    aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
    aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
    aws-region: ${{ env.AWS_REGION }}
    mask-aws-account-id: "true"
```

This action writes the credentials into the runner's environment variables. The AWS CLI reads those variables
automatically on every subsequent step — no extra configuration needed.

```
GitHub Secrets (encrypted)
        │
        ▼
aws-actions/configure-aws-credentials
        │  sets AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_DEFAULT_REGION
        ▼
Runner environment (ephemeral VM)
        │
        ├── aws ecr describe-repositories   ← reads env vars automatically
        ├── aws ecr create-repository
        └── aws ecr get-login-password
        ▼
AWS API
```

When the job finishes the VM is destroyed — credentials are gone with it.

**ECR Docker login is a separate concern**

Authenticating the AWS CLI is different from authenticating Docker to push/pull from ECR. ECR uses short-lived tokens
(valid 12 hours) that Docker understands. The `amazon-ecr-login` action bridges them:

```yaml
- name: Login to Amazon ECR
  uses: aws-actions/amazon-ecr-login@v2
```

This is the equivalent of:

```bash
aws ecr get-login-password --region us-east-2 | \
  docker login --username AWS --password-stdin \
  099554283130.dkr.ecr.us-east-2.amazonaws.com
```

After this step, both `aws` and `docker` commands are fully authenticated for the rest of the job.

### Idempotent Infrastructure Steps

Both infrastructure provisioning steps (5 and 7) follow the same pattern: **check first, act only if needed**.
This means they are safe to run on every deployment without side effects.

**Step 5 — ECR repositories** (runs on the runner against the AWS API):

```bash
if aws ecr describe-repositories --repository-names "$repo" 2>/dev/null; then
  echo "✅ Already exists: $repo"
else
  aws ecr create-repository --repository-name "$repo" ...
  echo "🆕 Created: $repo"
fi
```

**Step 7 — Docker on EC2** (runs on the EC2 instance via SSH):

```bash
if command -v docker &>/dev/null; then
  echo "✅ Docker already installed: $(docker --version)"
else
  # install docker via dnf ...
fi
```

On the **first deployment**, both steps provision the missing infrastructure automatically. On every subsequent
deployment they pass in under a second. No manual setup, no separate bootstrap scripts.

### Deployment Architecture on EC2

All three containers run inside a single Docker network (`hello-deploy-network`). Backend and frontend publish no
ports to the host — they communicate internally via Docker DNS. Only Nginx exposes port `80`.

```
┌─────────────────────────────────────────────────────────┐
│                      EC2 Instance                       │
│  ┌─────────────────────────────────────────────────┐    │
│  │         Docker Network: hello-deploy-network    │    │
│  │                                                 │    │
│  │   ┌─────────────┐      ┌─────────────┐          │    │
│  │   │   Nginx     │──────│  Frontend   │          │    │
│  │   │  (port 80)  │      │  (port 3000)│          │    │
│  │   └──────┬──────┘      └─────────────┘          │    │
│  │          │                                      │    │
│  │          └────────────────┐                     │    │
│  │                           ▼                     │    │
│  │                    ┌─────────────┐              │    │
│  │                    │   Backend   │              │    │
│  │                    │  (port 8000)│              │    │
│  │                    └─────────────┘              │    │
│  └─────────────────────────────────────────────────┘    │
│                          │                              │
│                          ▼                              │
│                    Internet (80/443)                    │
└─────────────────────────────────────────────────────────┘
```

Since all containers share the same Docker network, Nginx uses container names as hostnames
(`http://backend-container:8000/`) instead of `127.0.0.1`. Docker's internal DNS resolves these automatically.

---

## 🌐 Nginx Reverse Proxy

Nginx runs as a **Docker container** (built from `./nginx/Dockerfile`) and is deployed automatically by the workflow.

| Route     | Proxies to                      |
|-----------|---------------------------------|
| `/`       | `frontend-container:3000`       |
| `/api/`   | `backend-container:8000`        |
| `/health` | `backend-container:8000/health` |

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://frontend-container:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api/ {
        proxy_pass http://backend-container:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /health {
        proxy_pass http://backend-container:8000/health;
    }
}
```

> Since Nginx runs inside Docker, `proxy_pass` uses container names instead of `127.0.0.1`.
> Docker's internal DNS resolves them within `hello-deploy-network`.

---

## 🔍 Troubleshooting

| Check            | Command                                                                 |
|------------------|-------------------------------------------------------------------------|
| Backend directly | `docker exec nginx-container curl http://backend-container:8000/health` |
| Nginx syntax     | `sudo docker exec nginx-container nginx -t`                             |
| Active listeners | `sudo ss -tulpn`                                                        |
| Container logs   | `sudo docker logs <container-name>`                                     |
| Network inspect  | `sudo docker network inspect hello-deploy-network`                      |

---

## 🗺️ Environment Roadmap

| Branch / Tag | Environment | Status                  |
|--------------|-------------|-------------------------|
| `main`       | DEV         | ✅ Implemented           |
| `release/*`  | QA          | 🔜 Coming soon          |
| `uat-*`      | UAT         | 🔜 Coming soon          |
| `v*.*.*`     | PROD        | 🔜 With manual approval |

---

## ✅ Lessons Learned

1. **Use Docker networking for internal communication** — Container names act as hostnames. No need to publish ports for
   backend/frontend.
2. **Nginx as a container** — Simplifies deployment; the entire stack is containerized and versioned.
3. **Idempotent infrastructure steps** — Both ECR repo creation and Docker installation check before acting. Safe to run
   on every deployment.
4. **AWS CLI on the runner is pre-installed** — GitHub-hosted runners include the AWS CLI. Only credentials need to be
   injected via `configure-aws-credentials`.
5. **ECR auth and Docker auth are separate** — The AWS CLI and Docker require independent authentication steps even
   though both talk to ECR.
6. **Always verify the backend directly** (`docker exec nginx-container curl http://backend-container:8000/health`)
   before troubleshooting Nginx.
7. **Run `nginx -t` inside the container** before restarting: `docker exec nginx-container nginx -t`.
8. **Health checks in the workflow** — The pipeline waits up to 2.5 minutes for `/health` to return 200 before marking
   the deployment as failed.

---

## 📚 Next Teaching Topics

Below is the learning roadmap organized from foundational to advanced complexity.

### 🟢 Beginner — Core Concepts & Single Services

| #  | Topic                                       | Description                                                         |
|----|---------------------------------------------|---------------------------------------------------------------------|
| 1  | **Security Best Practices**                 | IAM policies, VPC, security groups, least-privilege access          |
| 2  | **Cost Optimization**                       | Spot instances, right-sizing, reserved instances, Savings Plans     |
| 3  | **Advanced Nginx Features**                 | SSL/TLS termination, caching layers, load balancing, rate limiting  |
| 4  | **SSL/TLS Certificate Management with ACM** | Request, validate, and attach certificates to ALB/CloudFront        |
| 5  | **Route 53 DNS Configuration**              | Custom domains, hosted zones, health checks, failover routing       |
| 6  | **S3 Bucket Deployment**                    | Object storage, static website hosting, bucket policies, CORS       |
| 7  | **CloudFront CDN Deployment**               | Distribute S3 and API Gateway content globally with edge caching    |
| 8  | **Postgres in a Container on EC2**          | Run PostgreSQL via Docker and connect from the backend container    |
| 9  | **DynamoDB Deployment**                     | Managed NoSQL tables, partition keys, GSIs, connection from backend |
| 10 | **Postgres RDS Deployment (EC2)**           | Managed relational DB, security groups, connection pooling from EC2 |

### 🟡 Intermediate — Managed Services & IaC

| #  | Topic                                     | Description                                                                  |
|----|-------------------------------------------|------------------------------------------------------------------------------|
| 11 | **Postgres RDS Deployment (Lambda)**      | RDS Proxy, IAM auth, VPC networking for serverless connections               |
| 12 | **Serverless Aurora Deployment (Lambda)** | Aurora Serverless v2, Data API, auto-scaling, pay-per-use                    |
| 13 | **Terraform for IaC**                     | Infrastructure as Code with HCL — state management, modules, workspaces      |
| 14 | **CloudFormation for IaC**                | Declarative infrastructure with YAML/JSON, stacks, drift detection           |
| 15 | **AWS CDK for IaC**                       | Programmatic infrastructure with Python/TypeScript — constructs, stacks      |
| 16 | **Lambda with Container Images**          | Package functions as Docker images, ECR integration, cold-start optimization |
| 17 | **API Gateway for REST APIs**             | Request/response transformation, throttling, API keys, usage plans           |
| 18 | **Cognito for AuthN/AuthZ**               | User pools, identity pools, OAuth2/OIDC, JWT validation                      |
| 19 | **Event-Driven Architecture (SNS + SQS)** | Pub/sub messaging, fan-out patterns, dead-letter queues                      |
| 20 | **EventBridge Deployment**                | Event bus, rules, targets, custom events, scheduled triggers for Lambda      |

### 🟠 Advanced — Orchestration, GitOps & Scaling

| #  | Topic                                           | Description                                                                        |
|----|-------------------------------------------------|------------------------------------------------------------------------------------|
| 21 | **ECS with Fargate**                            | Serverless container orchestration — task definitions, services, auto-scaling      |
| 22 | **EKS with Kubernetes**                         | Self-managed K8s — pods, deployments, services, ingress, Helm charts               |
| 23 | **Serverless Containers (Lambda + Fargate)**    | Choosing between serverless compute options based on workload                      |
| 24 | **Blue/Green and Canary Deployments**           | Zero-downtime releases, traffic shifting, rollback strategies                      |
| 25 | **GitOps with ArgoCD and Flux**                 | Declarative CD for K8s — automated sync, drift detection, Helm support             |
| 26 | **Caching Strategies with Redis / ElastiCache** | Session stores, query result caching, cache-aside vs. write-through                |
| 27 | **Sharding and Partitioning Strategies**        | Horizontal scaling databases — consistent hashing, range vs. hash sharding         |
| 28 | **GraphQL API with AppSync**                    | Managed GraphQL, real-time subscriptions, DynamoDB/Lambda data sources             |
| 29 | **Serverless WebSocket API**                    | API Gateway WebSocket routes + Lambda for real-time bidirectional comms            |
| 30 | **Step Functions**                              | Visual workflow orchestration — state machines, error handling, parallel execution |

### 🔴 Expert — Performance, Resilience & AI Integration

| #  | Topic                                       | Description                                                                 |
|----|---------------------------------------------|-----------------------------------------------------------------------------|
| 31 | **CI/CD with Jenkins, CircleCI, GitLab CI** | Multi-platform pipeline comparisons, self-hosted vs. SaaS runners           |
| 32 | **Monitoring with CloudWatch & DataDog**    | Metrics, alarms, dashboards, distributed tracing, log aggregation           |
| 33 | **ELK Stack for Logging**                   | Elasticsearch, Logstash, Kibana — centralized log analysis                  |
| 34 | **Stress Testing & Performance**            | Load test with 100k+ records — k6, Artillery, JMeter for backend/DB         |
| 35 | **Deadlocks, Livelocks & Race Conditions**  | Reproduce concurrency issues in DB/backend — mitigation strategies          |
| 36 | **IA Components (MCP Servers, LLM Tools)**  | Model Context Protocol, consume LLM APIs, RAG pipelines, prompt engineering |

---

> **Legend:** 🟢 Beginner → 🟡 Intermediate → 🟠 Advanced → 🔴 Expert
> Each topic builds on previous ones. It is recommended to follow the order above.
