import boto3
from datetime import date, timedelta
from app.schemas import EC2Metrics, ECRMetrics, CostMetrics

AWS_REGION = "us-east-2"


class AWSDashboardService:

    def __init__(self):
        self.ec2_client = boto3.client("ec2",        region_name=AWS_REGION)
        self.ecr_client = boto3.client("ecr",        region_name=AWS_REGION)
        self.cw_client  = boto3.client("cloudwatch", region_name=AWS_REGION)
        self.ce_client  = boto3.client("ce",         region_name="us-east-1")  # Cost Explorer is global, only us-east-1

    # ── EC2 ──────────────────────────────────────────────────────────────
    def get_ec2_metrics(self) -> list[EC2Metrics]:
        response = self.ec2_client.describe_instances()
        results: list[EC2Metrics] = []

        for reservation in response["Reservations"]:
            for instance in reservation["Instances"]:
                instance_id = instance["InstanceId"]
                state       = instance["State"]["Name"]
                cpu_percent = self._get_cpu(instance_id) if state == "running" else None

                results.append(EC2Metrics(
                    instance_id=instance_id,
                    state=state,
                    cpu_percent=cpu_percent,
                ))

        return results

    def _get_cpu(self, instance_id: str) -> float | None:
        from datetime import datetime, timezone

        now   = datetime.now(timezone.utc)
        start = now - timedelta(minutes=10)

        response = self.cw_client.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName="CPUUtilization",
            Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
            StartTime=start,
            EndTime=now,
            Period=300,
            Statistics=["Average"],
        )

        datapoints = response.get("Datapoints", [])
        if not datapoints:
            return None

        latest = max(datapoints, key=lambda d: d["Timestamp"])
        return round(latest["Average"], 2)

    # ── ECR ──────────────────────────────────────────────────────────────
    def get_ecr_metrics(self) -> list[ECRMetrics]:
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
        response = self.ecr_client.list_images(repositoryName=repository_name)
        return len(response.get("imageIds", []))

    # ── Cost Explorer ─────────────────────────────────────────────────────
    def get_cost_metrics(self) -> CostMetrics:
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