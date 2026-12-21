import asyncio
from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.services.metric_service import AWSDashboardService
from app.schemas import ResourceDashboardResponse

router = APIRouter(tags=["metrics"])


@router.get(
    "/api/resources/",
    response_model=ResourceDashboardResponse
)
async def get_resources():
    service = AWSDashboardService()

    ec2 = await run_in_threadpool(service.get_resource_metrics)

    return ResourceDashboardResponse(ec2=ec2)

