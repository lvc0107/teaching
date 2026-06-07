import asyncio
from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.services.metric_service import AWSDashboardService
from app.schemas import DashboardResponse

router = APIRouter(tags=["metrics"])


@router.get(
    "/metrics",
    response_model=DashboardResponse
)
async def get_dashboard():
    service = AWSDashboardService()

    ec2, ecr, costs = await asyncio.gather(
        run_in_threadpool(service.get_ec2_metrics),
        run_in_threadpool(service.get_ecr_metrics),
        run_in_threadpool(service.get_cost_metrics),
    )

    return DashboardResponse(
        ec2=ec2,
        ecr=ecr,
        costs=costs,
    )