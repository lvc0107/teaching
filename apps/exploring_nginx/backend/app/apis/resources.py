from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.services.metric_service import AWSDashboardService
from app.schemas import ResourceDashboardResponse

router = APIRouter(prefix="/api/resources", tags=["resources"])


@router.get("/", response_model=ResourceDashboardResponse)
async def get_resources():
    """Return resource metrics (CPU, memory, network) for EC2 instances."""
    service = AWSDashboardService()

    ec2 = await run_in_threadpool(service.get_resource_metrics)

    return ResourceDashboardResponse(ec2=ec2)

