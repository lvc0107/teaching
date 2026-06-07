# ECR Image Count — Quick Reference Guide

## 🎯 What is an ECR Image?

**Simple Answer:** A tagged version of your Docker image.

```
docker build → my-app:v1.0 → ECR (1 image)
docker build → my-app:v1.1 → ECR (2 images)
docker build → my-app:latest → ECR (3 images)
```

**image_count = 3** (three tagged entries in ECR)

---

## 🗂️ Terminology

| Term            | Meaning                             | Example                                |
|-----------------|-------------------------------------|----------------------------------------|
| **Image**       | Tagged version in ECR               | `backend:v1.0`                         |
| **Layer**       | Individual Docker filesystem change | Base OS, dependencies, code            |
| **Image Count** | Number of tags                      | If you have latest, v1, v2 → count = 3 |
| **Storage**     | Total unique layer bytes            | Shared across tags                     |

---

## 💾 Storage & Cost

### Naive Thinking (WRONG ❌)

```
If image A = 500 MB
   image B = 501 MB
   image C = 502 MB
Total storage = 500 + 501 + 502 = 1,503 MB
```

### Correct (RIGHT ✅)

```
Base layers (OS, dependencies): 500 MB
Layer in B (1 line changed): +1 MB
Layer in C (1 line changed): +1 MB
Total storage = ~510 MB (layer reuse!)
```

**Key Point:** ECR charges for UNIQUE bytes, not added image counts.

---

## 📊 Typical Lifecycle

Your deployment workflow typically looks like:

```
GitHub commit → GitHub Actions → Build Docker image → Tag + Push to ECR

Commit history:
v1.0 → tagged, pushed
v1.1 → tagged, pushed
v1.2 → tagged, pushed
latest → always re-tagged, pushed

ECR shows:
image_count = 4 (v1.0, v1.1, v1.2, latest)

But storage ≈ only base layers + small incrementals
```

---

## 🧹 Cleanup — Reduce image_count

### Why Clean Up?

- Save ECR storage costs
- Keep repository organized
- Easier to manage deployment history

### Option 1: Manual Delete via AWS CLI

```bash
# List all images in a repo
aws ecr describe-images \
  --repository-name backend \
  --query 'sort_by(imageDetails,& imagePushedAt)'

# Delete images older than a date
aws ecr batch-delete-image \
  --repository-name backend \
  --image-ids imageTag=v1.0

# Delete all but latest 10
aws ecr describe-images \
  --repository-name backend \
  --query 'sort_by(imageDetails,& imagePushedAt)[:-10].imageIds[]' \
  --output text | xargs -I {} \
  aws ecr batch-delete-image \
    --repository-name backend \
    --image-ids imageTag={}
```

### Option 2: ECR Lifecycle Policy (AUTO)

Go to **ECR → Repository → Lifecycle Policy**

```json
{
  "rules": [
    {
      "rulePriority": 1,
      "description": "Keep last 10 images, delete older",
      "selection": {
        "tagStatus": "any",
        "countType": "imageCountMoreThan",
        "countNumber": 10
      },
      "action": {
        "type": "expire"
      }
    }
  ]
}
```

**Effect:** After configuring, ECR automatically deletes oldest images when count exceeds 10.

---

## 💰 Cost Impact

### ECR Storage Pricing

**us-east-2 (example):** $0.10 per GB/month

### Scenario: 10 images, each ~500 MB

- **Without cleanup:**
    - image_count = 10
    - naive cost = 10 × $0.10 = $1/month (WRONG)
    - actual storage = ~510 MB (due to layers)
    - actual cost = $0.051/month ✅

- **After cleanup (keep last 3):**
    - image_count = 3
    - actual storage = ~510 MB (same; layers still reused)
    - actual cost = $0.051/month (same)

**Takeaway:** Cleaning up old images has *minimal* cost impact for small repositories. Main benefit is organization.

---

## 🔍 Common Questions

### Q: Does deleting an image free up storage?

**A:** Partially. If no other image references those layers, yes. If other tags use same layers, no (they're shared).

### Q: Does `latest` take extra space?

**A:** No. It's just another tag pointing to existing layers.

### Q: What if I have 1000 images?

**A:** Each tag adds a small entry. Total storage still just the sum of unique layers. But ECR will be hard to navigate.
Cleanup recommended.

### Q: Can I delete a tag without deleting the image?

**A:** AWS ECR doesn't distinguish. When you delete a tag, if no other tags reference those layers, they're deleted too.

### Q: How do I keep a "stable" version in ECR?

**A:** Tag with semantic versioning + keep `latest`, `stable`, etc.

```bash
docker tag my-app:abc123 my-app:v1.2.3
docker tag my-app:abc123 my-app:latest
docker tag my-app:abc123 my-app:stable

aws ecr put-image --repository-name backend --image-tag v1.2.3 ...
aws ecr put-image --repository-name backend --image-tag latest ...
aws ecr put-image --repository-name backend --image-tag stable ...
```

Then in lifecycle policy: keep tags matching `v*` and `stable`, delete `latest` after 30 days.

---

## 📈 Dashboard Metrics Display

When backend `/metrics` endpoint returns:

```json
{
  "ecr_metrics": [
    {
      "repository_name": "teaching/apps/hello_world/backend",
      "image_count": 5
    }
  ]
}
```

**Interpretation:**

- 5 tagged versions in the backend repo
- Storage ≈ 500-550 MB (depends on changes)
- Cost ≈ $0.05/month
- Can safely ignore unless troubleshooting storage issues

---

## 🎓 Learning Resources

- [AWS ECR Documentation](https://docs.aws.amazon.com/AmazonECR/latest/userguide/)
- [ECR Lifecycle Policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html)
- [Docker Layer Caching](https://docs.docker.com/build/cache/)
- [Semantic Versioning](https://semver.org/)

