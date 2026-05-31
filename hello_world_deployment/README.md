# Minimal FastAPI microservice to practice deployment pipelines.

## Endpoints

| Method | Route     | Description                                      |
|--------|-----------|--------------------------------------------------|
| GET    | `/`       | Hello World + environment info                   |
| GET    | `/ping`   | Returns how many times this endpoint was invoked |
| GET    | `/health` | Health check (used by GitHub Actions and LBs)    |

---

## Run locally

### With Docker Compose (recommended)

```bash
docker compose up --build
```

Then open:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

### Backend only

```bash
cd backend

# With Docker
docker build -t hello-deploy .
docker run -p 8000:8000 hello-deploy

# With UV
uv sync
uv run uvicorn main:app --reload

# Without Docker (pip)
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open: http://localhost:8000/docs

### Frontend only

```bash
cd frontend

# Install dependencies
npm install

# Development server
npm run dev

# Build for production
npm run build
```

Then open: http://localhost:5173

---

## AWS Console Setup (step-by-step)

### 1. Create ECR Repository

1.1. Go to **ECR → Repositories**
1.2. Click **Create repository**
1.3. Name: `teaching/ecr_deploy1`
1.4. Default configuration is fine
1.5. Note the **Repository URI** (e.g., `123456789.dkr.ecr.us-east-1.amazonaws.com/teaching/ecr_deploy1`)

### 2. Create IAM User for GitHub Actions

2.1. Go to **IAM → Users → Create user**
2.2. Name: `github-actions`
2.3. Uncheck "Provide user access to the AWS Management Console"
2.4. Click **Next**
2.5. Click **Create policy** with the following JSON:
(Or edit the policy after creating the user and attach it to the user: Add permissions → Create inline policy → JSON)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken"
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
        "ecr:CompleteLayerUpload"
      ],
      "Resource": "arn:aws:ecr:us-east-2:099554283130:repository/teaching/ecr_deploy1"
    }
  ]
}
```

2.6. Save and return to Users
2.7. Select the `github-actions` user and go to **Security credentials**
2.8. Click **Create access key** → **Command Line Interface**
2.9. **Copy and save** the `Access Key ID` and `Secret Access Key`
2.10. copy the `Access Key ID` and `Secret Access Key` to GitHub Secrets (see step 6 below)

### 3. Create EC2 Instance

3.1. Go to **EC2 → Instances → Launch instances**
3.2. Name: `deploy1-ec2` 
3.3. **AMI**: Amazon Linux 2023 (free tier) 
3.4. **Instance type**: `t2.micro` (free tier) 
3.5. **Key pair**: Create a new one (save the `.pem` file) 
    name: ec2-key-pair-for-deploy1
3.6. **Network settings**: Keep default VPC
3.7. **Firewall (security groups)**: Create security group with inbound rules (see step 5 below)
3.8. Click **Launch instance**

### 4. Create IAM Role for EC2

4.1. Go to **IAM → Roles → Create role**
4.2. Service: `EC2`
4.3. Create policy for EC2:
  name: `ec2-ecr-pull-policy`

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken",
        "ecr:BatchCheckLayerAvailability",
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage"
      ],
      "Resource": "*"
    }
  ]
}
```

4.4. Name: `ec2-hello-deploy-role`
4.5. Go to **EC2 → Instances** → select your instance
4.6. **Actions -> Security → Modify IAM instance profile** → select the created role

### 5. Configure Security Group

5.1. In **EC2 → Security Groups** (associated with your instance)
5.2. Click **Edit inbound rules**
5.3. Add:
- **Port 8000** (TCP) from anywhere (`0.0.0.0/0`) - for the app
- **Port 3000** (TCP) from anywhere (`0.0.0.0/0`) - for the app
- **Port 443** (TCP) from anywhere (`0.0.0.0/0`) - for the app
- **Port 22** (SSH) from your IP - for deployment

---

## 6. Required GitHub Secrets

6.1 Configure in **Repo-> Settings → Environments → DEV → Secrets**:

| Secret                  | Value                                |
|-------------------------|--------------------------------------|
| `AWS_ACCESS_KEY_ID`     | From IAM user `github-actions`       |
| `AWS_SECRET_ACCESS_KEY` | From IAM user `github-actions`       |
| `EC2_HOST`              | Public IP or DNS of the EC2 instance |
| `EC2_USER`              | `ec2-user` (Amazon Linux 2023)       |
| `EC2_SSH_KEY`           | Full contents of the `.pem` file     |

| Environment  | Value                        |
|--------------|------------------------------|
| `AWS_REGION` | `us-east-2` (or your region) |

> `BACKEND_REPOSITORY_NAME` and `FRONTEND_REPOSITORY_NAME` are configured in `.github/deploy-dev.yml` and do not need to
> be stored as secrets.

---

---

## 7. GitHub Actions Workflow

The file [.github/deploy-dev.yml](.github/deploy-dev.yml) should contain:

7.1. **Trigger**: Push to `main` branch
7.2. **Build**: Build the backend and frontend Docker images from `backend/` and `frontend/`
7.3. **Push**: Push both images to ECR
7.4. **Deploy**: SSH to EC2 and run both containers in the same Docker network so both services share the same host/VPC

   ```bash
   aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $(aws sts get-caller-identity --query Account --output text).dkr.ecr.$AWS_REGION.amazonaws.com
   docker pull $BACKEND_IMAGE_URI
   docker pull $FRONTEND_IMAGE_URI
   docker stop backend-container || true
   docker rm backend-container || true
   docker stop frontend-container || true
   docker rm frontend-container || true
   docker network create hello-deploy-network || true
   docker run -d --name backend-container --network hello-deploy-network -p 8000:8000 $BACKEND_IMAGE_URI
   docker run -d --name frontend-container --network hello-deploy-network -p 3000:3000 $FRONTEND_IMAGE_URI
   ```

---

## EC2 Setup (one-time)

```bash
# Amazon Linux 2023
sudo yum update -y
sudo yum install -y docker
sudo systemctl enable --now docker
sudo usermod -aG docker ec2-user

# Install AWS CLI v2
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip && sudo ./aws/install

# Logout and login again for ec2-user to have docker permissions
```

**Note**: The EC2 instance needs an **IAM Instance Profile** with `ecr:GetAuthorizationToken` and `ecr:BatchGetImage`
permissions to pull from ECR without hardcoded credentials.

---

## Future Environments

| Branch / Tag | Environment | Status                  |
|--------------|-------------|-------------------------|
| `main`       | DEV         | ✅ Implemented           |
| `release/*`  | QA          | 🔜 Coming soon          |
| tag `uat-*`  | UAT         | 🔜 Coming soon          |
| tag `v*.*.*` | PROD        | 🔜 With manual approval |

Docker on EC2
```
 echo "🔧 Installing Docker (Amazon Linux 2023)..."
-            sudo dnf update -y
-            sudo dnf install -y docker
-            sudo systemctl start docker
-            sudo systemctl enable docker
-            sudo usermod -aG docker $USER
-
-            echo "✅ Docker installed and started"
-
```

# Nginx Reverse Proxy Setup for Dockerized FastAPI + Svelte on EC2

## Why Use Nginx?

Nginx acts as a reverse proxy in front of your application containers.

### Benefits

* **Hide internal application ports** (3000, 8000) from the Internet.
* **Centralize SSL/TLS termination** (Let's Encrypt certificates).
* **Host multiple applications behind ports 80/443** using host- or path-based routing.
* **Protect against direct access to backend services**.
* **Add rate limiting and bot protection**.
* **Enable response compression**.
* **Reduce exposure of your technology stack and service versions**.
* **Provide a single public entry point for all services**.

### Architecture

```text
Internet
   |
   | 80 / 443
   v
Nginx
   ├── /       -> Frontend (Svelte)
   └── /api/   -> Backend (FastAPI)

Docker Host
   ├── Frontend Container (127.0.0.1:3000)
   └── Backend Container  (127.0.0.1:8000)
```

Only Nginx is publicly accessible.

---

# 1. Connect to the EC2 Instance

```bash
ssh -i "path/to/ec2-key.pem" ec2-user@<EC2_PUBLIC_IP>
```

---

# 2. Install Nginx

```bash
sudo dnf update -y
sudo dnf install -y nginx

sudo systemctl enable nginx
sudo systemctl start nginx
```

Verify:

```bash
sudo systemctl status nginx
```

---

# 3. Configure Firewall

Open only:

* SSH (22)
* HTTP (80)
* HTTPS (443)

Amazon Linux:

```bash
sudo dnf install -y iptables-services

sudo systemctl enable iptables
sudo systemctl start iptables

sudo iptables -F

sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT

sudo iptables-save | sudo tee /etc/sysconfig/iptables
```

Verify:

```bash
sudo iptables -L -n -v
```

---

# 4. Run Containers on Localhost Only

Expose services only to the local machine.

```bash
docker run -d \
  --name backend-container \
  --restart unless-stopped \
  -p 127.0.0.1:8000:8000 \
  backend-image
```

```bash
docker run -d \
  --name frontend-container \
  --restart unless-stopped \
  -p 127.0.0.1:3000:3000 \
  frontend-image
```

Verify:

```bash
docker ps
```

Expected:

```text
frontend-container   127.0.0.1:3000->3000/tcp
backend-container    127.0.0.1:8000->8000/tcp
```

This prevents direct access to application ports from the Internet.

---

# 5. Verify the Backend Directly

Before involving Nginx, confirm the application works.

```bash
curl http://127.0.0.1:8000/health
```

Expected:

```json
{"status":"ok"}
```

If this fails, the issue is in the application, not Nginx.

---

# 6. Configure Nginx Reverse Proxy

Create:

```bash
sudo vim /etc/nginx/conf.d/myapp.conf
```

```nginx
server {
    listen 80 default_server;
    listen [::]:80 default_server;

    server_name _;

    # Frontend
    location / {
        proxy_pass http://127.0.0.1:3000;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Backend API
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Health Check
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
    }

    proxy_read_timeout 300;
    proxy_send_timeout 300;
}
```

---

# 7. Ensure Nginx Loads conf.d

File:

```bash
/etc/nginx/nginx.conf
```

Inside the `http {}` block:

```nginx
http {
    include mime.types;
    default_type application/octet-stream;

    include /etc/nginx/conf.d/*.conf;
}
```

Without this line, Nginx ignores all files under:

```bash
/etc/nginx/conf.d/
```

---

# 8. Validate Configuration

Always validate before restarting:

```bash
sudo nginx -t
```

Expected:

```text
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

Common error:

```text
host not found in upstream "127.0.0health"
```

Cause:

```nginx
proxy_pass http://127.0.0health;
```

Correct:

```nginx
proxy_pass http://127.0.0.1:8000/health;
```

---

# 9. Restart Nginx

```bash
sudo systemctl restart nginx
```

Verify:

```bash
sudo systemctl status nginx
```

Expected:

```text
Active: active (running)
```

---

# 10. Verify Listening Ports

```bash
sudo ss -tulpn | grep LISTEN
```

Expected:

```text
0.0.0.0:80      nginx
127.0.0.1:3000 docker-proxy
127.0.0.1:8000 docker-proxy
```

If port 80 is missing, Nginx is not serving requests.

---

# 11. Test End-to-End Routing

Through Nginx:

```bash
curl http://localhost/health
```

Expected:

```json
{"status":"ok"}
```

Frontend:

```bash
curl http://localhost
```

Backend:

```bash
curl http://localhost/api/...
```

---

# 12. GitHub Actions Health Check

Example deployment verification:

```bash
for i in $(seq 1 15); do
  sleep 4

  STATUS=$(curl -s -o /dev/null \
      -w "%{http_code}" \
      http://localhost/health || true)

  if [ "$STATUS" = "200" ]; then
    echo "Backend is healthy"
    exit 0
  fi

  echo "Attempt $i failed with HTTP $STATUS"
done

echo "Health check failed"
exit 1
```

---

# Troubleshooting Checklist

### Backend

```bash
curl http://127.0.0.1:8000/health
```

### Nginx Syntax

```bash
sudo nginx -t
```

### Loaded Configuration

```bash
sudo nginx -T
```

### Active Listeners

```bash
sudo ss -tulpn
```

### Nginx Logs

```bash
sudo journalctl -u nginx -n 100
```

```bash
sudo tail -100 /var/log/nginx/error.log
```

### Docker Logs

```bash
docker logs backend-container
```

```bash
docker logs frontend-container
```

---

# Lessons Learned

1. Verify the backend directly before troubleshooting Nginx.
2. Always run `nginx -t` before restarting.
3. Ensure `include /etc/nginx/conf.d/*.conf;` exists in `nginx.conf`.
4. Verify Nginx is listening on port 80 using `ss -tulpn`.
5. A typo in `proxy_pass` can prevent Nginx from starting.
6. Bind application containers to `127.0.0.1` and expose only Nginx publicly.
7. Test health checks both directly (`127.0.0.1:8000`) and through Nginx (`localhost`).
