# AWS Documentation Enhancement Summary

## 📚 What Was Added

### 1. **IAM & Security Documentation** (Main README)

#### Enhanced IAM User for GitHub Actions

- Detailed breakdown of each ECR permission
- Explains why each permission is needed
- Least-privilege principle highlighted
- Table showing permission purposes

**Key additions:**

- `ecr:GetAuthorizationToken` — Docker authentication
- `ecr:CreateRepository` — Auto-repo creation (idempotent)
- `ecr:PutImage` — Image uploads
- `ecr:*LayerUpload` — Layer management
- `ecr:BatchCheckLayerAvailability` — Cache optimization

#### Enhanced IAM Role for EC2

- Clarifies why each permission is for EC2 instance
- Explains the three main permission groups:
    1. **ECRPull** — Pull Docker images for deployment
    2. **EC2Metrics** — Fetch instance metrics from CloudWatch
    3. **CostExplorer** — Query spending data
- Notes about Cost Explorer region (us-east-1 only)

#### Expanded Security Groups

- **Inbound rules table** with:
    - Port numbers
    - Protocols
    - CIDR blocks
    - Purpose of each rule
- **Security best practices:**
    - SSH to your IP only (not 0.0.0.0/0)
    - HTTP/HTTPS open to public (for web traffic)
    - Backend/Frontend ports NOT exposed (proxied via Nginx)
- **Ports NOT to open:**
    - 3000 (Frontend)
    - 8000 (Backend API)
    - MySQL ports (RDS handled separately)

---

### 2. **EC2 Instance Specifications** (Main README)

New comprehensive section: **"6. EC2 Instance Specifications & Metrics"**

#### t2.micro Hardware Resources

| Resource   | Value       | Notes             |
|------------|-------------|-------------------|
| vCPU       | 1           | Single-threaded   |
| Memory     | 1 GB        | Total system RAM  |
| Network    | 5 Gbps      | Shared, burstable |
| Disk (EBS) | 8 GB        | Root volume       |
| CPU Speed  | 2.4-3.3 GHz | Shared processors |

#### Available Metrics Collected

- **CloudWatch metrics** (AWS-collected automatically):
    - CPU Utilization ✅
    - Network In/Out ✅
    - EBS volume metrics ✅

- **System metrics** (manual setup for baseline):
    - Memory usage — Requires CloudWatch Agent
    - Disk usage — SSH check with `df -h`

#### Metrics Collection Details

- Table showing source, what it measures, and who collects it
- Example Python code from `metric_service.py`
- Instructions for enabling CloudWatch Agent

#### Cost Analysis

| Component         | Free Tier | After Free Tier |
|-------------------|-----------|-----------------|
| EC2 t2.micro      | 750h/mo   | ~$9/mo          |
| EBS 8GB           | 30GB/mo   | ~$0.80/mo       |
| CloudWatch        | Included  | ~$0.10          |
| Data Transfer Out | 1GB/mo    | $0.09/GB        |
| **Total**         | Free      | **~$10/mo**     |

---

### 3. **ECR Image Count Explanation** (metric_service.py)

Comprehensive documentation in `_get_image_count()` method:

#### What is an "ECR Image"?

- **Definition:** A tagged version of your Docker image
- **NOT a unique binary** — just metadata pointing to layers

#### Example Scenario

```
docker push backend:v1.0
docker push backend:v1.1
docker push backend:v1.2
docker push backend:latest
→ image_count = 4 (four tags)
```

#### Key Concepts Explained

1. **Docker Layer Sharing**
    - When v1.1 slightly modifies v1.0:
        - Unchanged layers reused (saves space)
        - Only new layers stored
        - But image_count still increments

2. **Storage Cost NOT Linear**
    - Example: v1.0 (500MB) + v1.1 (501MB) + v1.2 (502MB)
    - Naive sum: 1,503 MB
    - Actual storage: ~510 MB (due to layer reuse)
    - ECR billing = total unique layers, not image count

3. **Cleanup Strategies**
    - Remove old tags to save storage
    - AWS CLI commands provided for cleanup
    - ECR lifecycle policies for auto-delete
    - Example: Keep only last 10 images

---

### 4. **Enhanced Metrics Endpoint Documentation** (Backend README)

Expanded `/metrics` endpoint documentation with:

#### Response Structure

Complete JSON example showing:

- EC2 metrics (instance_id, state, cpu_percent)
- ECR metrics (repository_name, image_count)
- Cost metrics (month_to_date_usd, today_usd)

#### EC2 Metrics Interpretation

| CPU Usage | Meaning                      |
|-----------|------------------------------|
| 0-5%      | Idle; minimal traffic        |
| 5-20%     | Light load; normal           |
| 20-50%    | Medium load; processing      |
| 50-100%   | Heavy load; near capacity    |
| 100%      | Saturated; using CPU credits |

#### ECR Storage Cleanup

- Commands to delete old images
- Keep most recent N images
- AWS CLI batch-delete-image usage

#### Cost Explorer Info

- Note about ~24-hour delay
- `today_usd` shows yesterday's cost
- API only available in us-east-1

#### IAM Permissions Required

- Complete JSON policy for metrics collection
- EC2, CloudWatch, ECR, Cost Explorer actions

#### Implementation Reference

- Points to `app/services/metric_service.py`
- Links to detailed inline documentation

---

### 5. **Comprehensive Code Documentation** (metric_service.py)

#### Module-level docstring

- Overview of what metrics are collected
- List of AWS services integrated
- Note about IAM role requirement

#### AWSDashboardService class

- Detailed docstring with IAM permissions required
- Reference to which actions need which permissions

#### get_ec2_metrics() method

- Explains what metrics are collected
- t2.micro resource specifications
- Note: CPU only fetched when instance running

#### _get_cpu() method

- CloudWatch data collection explained
- t2.micro CPU behavior (baseline vs burst)
- CPU credit system explained
- Typical CPU values for different loads
- Notes about data granularity (1-min, 5-min, 10-min)

#### get_ecr_metrics() method

- Returns repository names and image counts
- Complete example output

#### _get_image_count() method (MAIN EXPLANATION)

- **EXTENSIVE DOCUMENTATION** (80+ lines)
- What ECR image means
- Layer reuse vs. image count
- Storage cost calculations with examples
- Cleanup strategies with AWS CLI commands
- ECR lifecycle policies JSON example
- Explains why image_count ≠ storage cost

#### get_cost_metrics() method

- Cost Explorer API details (us-east-1 only)
- 24-hour delay explanation
- t2.micro cost breakdown
- Monthly cost estimates

---

## ✅ Questions Answered

### Q1: IAM, Security Groups, and Rules?

**A:** ✅ Added detailed breakdown in main README:

- IAM user permissions table
- EC2 IAM role permissions table
- Security group inbound rules with purposes
- Ports NOT to open
- SSH security best practices
- Least-privilege principle

### Q2: EC2 Memory, Network, and Other Resources?

**A:** ✅ Added comprehensive section:

- t2.micro specifications table
- 1 vCPU, 1 GB RAM, 8 GB disk details
- Network capacity (5 Gbps burstable)
- CloudWatch metrics available
- Optional memory metrics (CloudWatch Agent)
- Cost breakdown table

## 🎯 Key Takeaways

1. **IAM = Least Privilege**
    - Each service gets only what it needs
    - Permissions are specific to resource ARNs
    - Audit trail maintained for security

2. **Security Groups = Network Firewall**
    - Whitelist approach (only open what's needed)
    - Backend/Frontend not public (Nginx proxies)
    - SSH restricted to your IP

3. **EC2 t2.micro Resources**
    - 1 vCPU (burstable with credits)
    - 1 GB RAM — suitable for light-to-medium loads
    - Metrics collected from CloudWatch
    - Cost: ~$10/month after free tier

4. **ECR Image Count**
    - Counts tags, NOT storage
    - Layers shared between similar images
    - Storage cost = unique bytes, not image count
    - Cleanup with lifecycle policies saves money

---
