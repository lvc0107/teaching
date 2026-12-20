from pydantic import BaseModel


class ResourceMetrics(BaseModel):
    instance_id: str
    cpu_percent: float | None
    memory_percent: float | None
    network_in: float | None
    network_out: float | None


class ResourceDashboardResponse(BaseModel):
    ec2: list[ResourceMetrics]

