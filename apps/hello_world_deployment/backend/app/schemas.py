from pydantic import BaseModel


class EC2Metrics(BaseModel):
    instance_id: str
    state: str
    cpu_percent: float | None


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