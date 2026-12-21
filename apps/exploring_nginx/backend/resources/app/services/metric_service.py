"""
Copied AWSDashboardService for resources microservice (CPU, memory, network, costs)
"""

import boto3
from app import schemas
from datetime import datetime, UTC, timedelta

AWS_REGION = "us-east-2"


class AWSDashboardService:
    def __init__(self):
        self.ec2_client = boto3.client("ec2", region_name=AWS_REGION)
        self.cw_client = boto3.client("cloudwatch", region_name=AWS_REGION)

    def _get_cpu(self, instance_id: str) -> float | None:
        now = datetime.now(UTC)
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

    def _get_network(self, instance_id: str) -> tuple[float | None, float | None]:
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

        return _query("NetworkIn"), _query("NetworkOut")

    def _get_memory(self, instance_id: str) -> float | None:
        now = datetime.now(UTC)
        start = now - timedelta(minutes=10)
        candidates = [
            ("CWAgent", "mem_used_percent", [{"Name": "InstanceId", "Value": instance_id}]),
            ("System/Linux", "MemoryUtilization", [{"Name": "InstanceId", "Value": instance_id}]),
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

    def get_resource_metrics(self):
        response = self.ec2_client.describe_instances()
        results = []
        for reservation in response["Reservations"]:
            for instance in reservation["Instances"]:
                instance_id = instance["InstanceId"]
                state = instance["State"]["Name"]
                if state != "running":
                    results.append(schemas.ResourceMetrics(instance_id=instance_id, cpu_percent=None, memory_percent=None, network_in=None, network_out=None))
                    continue
                cpu = self._get_cpu(instance_id)
                mem = self._get_memory(instance_id)
                net_in, net_out = self._get_network(instance_id)
                results.append(schemas.ResourceMetrics(instance_id=instance_id, cpu_percent=cpu, memory_percent=mem, network_in=net_in, network_out=net_out))
        return results

