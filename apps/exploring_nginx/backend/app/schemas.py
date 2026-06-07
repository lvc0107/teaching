from pydantic import BaseModel


class EC2Metrics(BaseModel):
    instance_id: str
    state: str
    cpu_percent: float | None
    memory_percent: float | None = None
    network_in: float | None = None
    network_out: float | None = None


class ECRMetrics(BaseModel):
    repository_name: str
    image_count: int


class CostMetrics(BaseModel):
    month_to_date_usd: float
    today_usd: float


class DashboardResponse(BaseModel):
    ec2: list[EC2Metrics]
    ecr: list[ECRMetrics]
    costs: CostMetrics


class ResourceMetrics(BaseModel):
    instance_id: str
    cpu_percent: float | None
    memory_percent: float | None
    network_in: float | None
    network_out: float | None


class ResourceDashboardResponse(BaseModel):
    ec2: list[ResourceMetrics]
