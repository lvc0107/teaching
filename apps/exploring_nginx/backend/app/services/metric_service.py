"""
AWS Metrics Service — Real-time dashboard data collection

This module aggregates AWS metrics from multiple services:
- EC2: Instance state and CPU utilization
- ECR: Container image repository metrics
- Cost Explorer: Daily and monthly spend tracking

All metrics are collected via IAM role on the EC2 instance.
"""

import boto3
from app import schemas
from app.schemas import EC2Metrics, ECRMetrics, CostMetrics
from datetime import datetime, UTC, date, timedelta

AWS_REGION = "us-east-2"


class AWSDashboardService:
    """
    Aggregates AWS metrics for monitoring dashboard
    
    Requires IAM permissions:
    - ec2:DescribeInstances
    - cloudwatch:GetMetricStatistics
    - ecr:DescribeRepositories, ecr:ListImages
    - ce:GetCostAndUsage
    """

    def __init__(self):
        self.ec2_client = boto3.client("ec2",        region_name=AWS_REGION)
        self.ecr_client = boto3.client("ecr",        region_name=AWS_REGION)
        self.cw_client  = boto3.client("cloudwatch", region_name=AWS_REGION)
        self.ce_client  = boto3.client("ce",         region_name="us-east-1")  # Cost Explorer is global, only us-east-1

    # ── EC2 ──────────────────────────────────────────────────────────────
    def get_ec2_metrics(self) -> list[EC2Metrics]:
        """
        Get CPU and state metrics for all EC2 instances
        
        Returns metrics from EC2 DescribeInstances and CloudWatch.
        
        Available Resources per Instance (t2.micro):
        - vCPU: 1 (virtual processor)
        - Memory (RAM): 1 GB total system memory
        - Network: Up to 5 Gbps (burstable)
        - Disk (EBS): 8 GB (root volume)
        - CPU Credits: t2 instances are "burstable" — accumulate credits for spikes
        
        Each metric point represents average over 10-minute window.
        """
        response = self.ec2_client.describe_instances()
        results: list[EC2Metrics] = []

        for reservation in response["Reservations"]:
            for instance in reservation["Instances"]:
                instance_id = instance["InstanceId"]
                state       = instance["State"]["Name"]
                
                # Only fetch CPU if running (stopped instances don't report metrics)
                cpu_percent = self._get_cpu(instance_id) if state == "running" else None

                results.append(EC2Metrics(
                    instance_id=instance_id,
                    state=state,
                    cpu_percent=cpu_percent,
                ))

        return results

    def _get_cpu(self, instance_id: str) -> float | None:
        """
        Get CPU utilization percentage from CloudWatch
        
        Returns the average CPU usage over the last 10 minutes.
        
        Notes on CPU Metrics:
        - t2.micro can burst to 100% briefly, then settles to baseline (~5%)
        - CloudWatch stores data in 1-minute granularity, returns requested period average
        - Returns None if instance just started (no data yet)
        - "Baseline" for t2.micro = ~5% (CPU credit accumulation)
        - "Burst" for t2.micro = up to 100% (consumes accumulated credits)
        
        Typical values:
        - Idle server: 2-5%
        - Light load: 10-20%
        - Medium load: 30-50%
        - Heavy load: 70%+
        - Full capacity: 100%
        """

        now   = datetime.now(UTC)
        start = now - timedelta(minutes=10)

        response = self.cw_client.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName="CPUUtilization",
            Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
            StartTime=start,
            EndTime=now,
            Period=300,  # 5-minute average
            Statistics=["Average"],
        )

        datapoints = response.get("Datapoints", [])
        if not datapoints:
            return None

        latest = max(datapoints, key=lambda d: d["Timestamp"])
        return round(latest["Average"], 2)

    def _get_network(self, instance_id: str) -> tuple[float | None, float | None]:
        """
        Return network in/out (bytes) averaged over the last 5 minutes.
        Returns (network_in, network_out) in bytes.
        """
        now = datetime.now(UTC)
        start = now - timedelta(minutes=10)

        def _query(metric_name: str) -> float | None:
            resp = self.cw_client.get_metric_statistics(
                Namespace="AWS/EC2",
                MetricName=metric_name,
                Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
                StartTime=start,
                EndTime=now,
                Period=300,
                Statistics=["Average"],
            )
            dps = resp.get("Datapoints", [])
            if not dps:
                return None
            latest = max(dps, key=lambda d: d["Timestamp"])
            return round(latest["Average"], 2)

        net_in = _query("NetworkIn")
        net_out = _query("NetworkOut")
        return net_in, net_out

    def _get_memory(self, instance_id: str) -> float | None:
        """
        Attempt to read memory usage percent for an EC2 instance from CloudWatch.

        Memory metrics are not available by default. The CloudWatch Agent must
        be installed and configured to publish memory metrics (commonly under
        the "CWAgent" namespace with metric names like 'mem_used_percent').

        This method tries a couple of common namespaces/metric names and returns
        the first successful value or None.
        """
        now = datetime.now(UTC)
        start = now - timedelta(minutes=10)

        # Candidate queries: (Namespace, MetricName, Dimensions)
        candidates = [
            ("CWAgent", "mem_used_percent", [{"Name": "InstanceId", "Value": instance_id}]),
            ("System/Linux", "MemoryUtilization", [{"Name": "InstanceId", "Value": instance_id}]),
            ("AWS/EC2", "MemoryUtilization", [{"Name": "InstanceId", "Value": instance_id}]),
        ]

        for namespace, metric, dims in candidates:
            try:
                resp = self.cw_client.get_metric_statistics(
                    Namespace=namespace,
                    MetricName=metric,
                    Dimensions=dims,
                    StartTime=start,
                    EndTime=now,
                    Period=300,
                    Statistics=["Average"],
                )
            except Exception:
                continue

            dps = resp.get("Datapoints", [])
            if not dps:
                continue
            latest = max(dps, key=lambda d: d["Timestamp"])
            return round(latest["Average"], 2)

        return None

    # ── ECR ──────────────────────────────────────────────────────────────
    def get_ecr_metrics(self) -> list[ECRMetrics]:
        """
        Get metrics for all ECR repositories in the account
        
        Returns:
            list[ECRMetrics]: Repository name and image count for each repo
            
        Example:
            [
                ECRMetrics(repository_name="teaching/apps/hello_world/backend", image_count=5),
                ECRMetrics(repository_name="teaching/apps/hello_world/frontend", image_count=3),
                ECRMetrics(repository_name="teaching/apps/hello_world/nginx", image_count=2),
            ]
        """
        response = self.ecr_client.describe_repositories()
        results: list[ECRMetrics] = []

        for repo in response["repositories"]:
            repo_name   = repo["repositoryName"]
            image_count = self._get_image_count(repo_name)

            results.append(ECRMetrics(
                repository_name=repo_name,
                image_count=image_count,
            ))

        return results

    def _get_image_count(self, repository_name: str) -> int:
        """
        Count all Docker images in an ECR repository
        
        Important Clarification — What is an "ECR Image"?
        
        In ECR terminology, an "image" = a tagged version of your Docker image.
        
        Example Scenario:
            Docker build → docker tag my-app:1.0 → ECR
            Docker build → docker tag my-app:1.1 → ECR
            Docker build → docker tag my-app:latest → ECR
            
            Result: image_count = 3 (three different tagged versions)
        
        Breaking Down "Image Count":
        
        1. **Each docker push creates a new image entry**
           - `docker push 123456.dkr.ecr.us-east-2.amazonaws.com/backend:v1.0`
           - `docker push 123456.dkr.ecr.us-east-2.amazonaws.com/backend:v1.1`
           - `docker push 123456.dkr.ecr.us-east-2.amazonaws.com/backend:latest`
           = 3 images total
        
        2. **Tags are metadata; layers are reused**
           - If v1.1 only changed 2 lines of code:
             * Unchanged layers shared with v1.0 (saves space)
             * Only new layers stored (saves storage cost)
           - But image_count still = 3 (three tag entries)
        
        3. **Cost implications**
           - Storage cost = total size of all unique layers across all tags
           - Not linear with image_count
           - Example: v1.0 (500MB) → v1.1 (501MB) → v1.2 (502MB)
             * Total storage ≠ 500+501+502 = 1503MB
             * Actual ≈ 500MB base + 1MB incrementals = ~510MB (due to layer reuse)
        
        4. **Cleanup strategies**
        
           Remove old images to save storage:
           ```bash
           # Remove old tags (keep latest 5)
           aws ecr describe-images --repository-name backend --query 'sort_by(imageDetails,& imagePushedAt)[:-5].imageIds[]' --output text | \
           xargs -I {} aws ecr batch-delete-image --repository-name backend --image-ids imageTag={}
           ```
           
           Or use ECR lifecycle policies to auto-delete old images:
           ```json
           {
             "rules": [
               {
                 "rulePriority": 1,
                 "description": "Keep last 10 images",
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
        
        Args:
            repository_name: ECR repository name (e.g., "teaching/apps/hello_world/backend")
        
        Returns:
            int: Number of distinct tagged images in the repository
        """
        response = self.ecr_client.list_images(repositoryName=repository_name)
        return len(response.get("imageIds", []))

    # ── Resource Aggregation ───────────────────────────────────────────────
    def get_resource_metrics(self) -> list[schemas.ResourceMetrics]:
        """
        Return resource-focused metrics for EC2 instances: CPU, memory, network in/out.
        """
        response = self.ec2_client.describe_instances()
        results: list[ResourceMetrics] = []

        for reservation in response["Reservations"]:
            for instance in reservation["Instances"]:
                instance_id = instance["InstanceId"]
                state = instance["State"]["Name"]

                if state != "running":
                    results.append(schemas.ResourceMetrics(
                        instance_id=instance_id,
                        cpu_percent=None,
                        memory_percent=None,
                        network_in=None,
                        network_out=None,
                    ))
                    continue

                cpu = self._get_cpu(instance_id)
                mem = self._get_memory(instance_id)
                net_in, net_out = self._get_network(instance_id)

                results.append(schemas.ResourceMetrics(
                    instance_id=instance_id,
                    cpu_percent=cpu,
                    memory_percent=mem,
                    network_in=net_in,
                    network_out=net_out,
                ))

        return results

    # ── Cost Explorer ─────────────────────────────────────────────────────
    def get_cost_metrics(self) -> CostMetrics:
        """
        Get daily and month-to-date AWS costs via Cost Explorer API
        
        Important: Cost Explorer API:
        - Only available in us-east-1 region (hardcoded in __init__)
        - Has ~24-hour delay (yesterday's cost is latest available)
        - Returns UnblendedCost (cost after credits, before reservations)
        
        Returned Costs:
        - today_usd: Yesterday's actual cost (most recent available)
        - month_to_date_usd: Total from 1st of month to today
        
        Cost Breakdown (t2.micro free tier):
        - EC2: $9/month (after free tier)
        - EBS: $0.80/month (8GB x $0.10/GB)
        - Data Transfer: $0.09/GB
        - Other: minimal (<$1)
        
        Typical monthly cost: $10-15 (after free tier)
        """
        today     = date.today()
        yesterday = today - timedelta(days=1)
        first_day = today.replace(day=1)

        # Month-to-date: if today is the 1st, there's no range yet → return 0
        if first_day == today:
            mtd_usd = 0.0
        else:
            mtd = self.ce_client.get_cost_and_usage(
                TimePeriod={"Start": first_day.isoformat(), "End": today.isoformat()},
                Granularity="MONTHLY",
                Metrics=["UnblendedCost"],
            )
            mtd_usd = float(
                mtd["ResultsByTime"][0]["Total"]["UnblendedCost"]["Amount"]
                if mtd["ResultsByTime"] else 0
            )

        # Yesterday's cost (most granular available — Cost Explorer has ~24h delay)
        daily = self.ce_client.get_cost_and_usage(
            TimePeriod={"Start": yesterday.isoformat(), "End": today.isoformat()},
            Granularity="DAILY",
            Metrics=["UnblendedCost"],
        )
        today_usd = float(
            daily["ResultsByTime"][0]["Total"]["UnblendedCost"]["Amount"]
            if daily["ResultsByTime"] else 0
        )

        return CostMetrics(
            month_to_date_usd=round(mtd_usd, 4),
            today_usd=round(today_usd, 4),
        )