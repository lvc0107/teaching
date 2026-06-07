# Lab0:  Hello Deploy — FastAPI + Svelte Microservice

> Minimal microservice to practice CI/CD deployment pipelines on AWS (ECR + EC2 + GitHub Actions).
> The deployment is fully automated via GitHub Actions — see [
.github/workflows/deploy-hello-world.yml`](../../.github/workflows/deploy-hello-world.yml).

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
go  to "http://localhost:8080/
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

```bash
UVICORN_PORT=9000 ./run_server.sh
UVICORN_LOG_LEVEL=debug ./run_server.sh
```

**Option 2 — UV directly**

```bash
uv sync
uv run uvicorn main:app --reload --port 8000
```

**Open in browser once running:**

| URL                           | Description                       |
|-------------------------------|-----------------------------------|
| http://localhost:8000/        | Hello World                       |
| http://localhost:8000/ping    | Ping counter                      |
| http://localhost:8000/health  | Health check → `{"status": "ok"}` |
| http://localhost:8000/metrics | Metrics                           |
| http://localhost:8000/docs    | Interactive API docs (Swagger UI) |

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

ECR repositories are **created automatically** by the GitHub Actions workflow (step 5 — *Ensure ECR repositories
exist*).
The workflow checks if each repo exists before creating it, so the step is **idempotent** — safe to run on every
deployment.

| Image    | ECR Repository path                  |
|----------|--------------------------------------|
| Backend  | `teaching/apps/hello_world/backend`  |
| Frontend | `teaching/apps/hello_world/frontend` |
| Nginx    | `teaching/apps/hello_world/nginx`    |

If you prefer to create them manually first:

1. Go to **ECR → Repositories → Create repository**
2. Create one repository for each path above
3. Note the **Registry URI** (e.g., `123456789.dkr.ecr.us-east-2.amazonaws.com`)

### 2. Create IAM User for GitHub Actions

1. Go to **IAM → Users → Create user**
    - Name: `github-actions`
    - Uncheck "Provide user access to the AWS Management Console"
2. Attach a custom policy (or create inline policy):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken",
        "ecr:CreateRepository"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ecr:BatchCheckLayerAvailability",
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage",
        "ecr:PutImage",
        "ecr:InitiateLayerUpload",
        "ecr:UploadLayerPart",
        "ecr:CompleteLayerUpload",
        "ecr:DescribeRepositories"
      ],
      "Resource": [
        "arn:aws:ecr:us-east-2:099554283130:repository/teaching/apps/hello_world/backend",
        "arn:aws:ecr:us-east-2:099554283130:repository/teaching/apps/hello_world/frontend",
        "arn:aws:ecr:us-east-2:099554283130:repository/teaching/apps/hello_world/nginx"
      ]
    }
  ]
}
```

> `ecr:DescribeRepositories` and `ecr:CreateRepository` are required by the automated repo creation step in the
> workflow.

3. Go to **Security credentials → Create access key → Command Line Interface**
4. Save the `Access Key ID` and `Secret Access Key` for GitHub Secrets (see step 6)

### 3. Create EC2 Instance

1. Go to **EC2 → Instances → Launch instances**
    - Name: `deploy1-ec2`
    - AMI: **Amazon Linux 2023** (free tier)
    - Instance type: `t2.micro` (free tier)
    - Key pair: `ec2-key-pair-for-deploy1` (create new, save `.pem` file)
    - Network: default VPC
    - Security group: create new (see step 5)

> **Note:** Docker is installed automatically on first deployment by the GitHub Actions workflow (step 7 — *Ensure
Docker is installed on EC2*). No manual EC2 setup is required.

### 4. Create IAM Role for EC2

1. Go to **IAM → Roles → Create role**
    - Service: `EC2`
    - Attach custom policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ECRAccess",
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

2. Name: `ec2-hello-deploy-role`
3. Attach to instance: **EC2 → Instances → Actions → Security → Modify IAM instance profile**

### 5. Configure Security Group

| Port | Protocol | Source      | Purpose      |
|------|----------|-------------|--------------|
| 22   | TCP      | Your IP     | SSH          |
| 80   | TCP      | `0.0.0.0/0` | HTTP (Nginx) |
| 443  | TCP      | `0.0.0.0/0` | HTTPS        |

> **Note:** Ports 3000 and 8000 are **not** exposed publicly. Nginx proxies traffic internally via the Docker network.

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
