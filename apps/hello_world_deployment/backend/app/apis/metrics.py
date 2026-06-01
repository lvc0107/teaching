# from fastapi import APIRouter
# from fastapi.concurrency import run_in_threadpool
#
# from app.services.metric_service import AWSDashboardService
# from app.schemas.metrics import DashboardResponse
#
# router = APIRouter()
#
#
# service = AWSDashboardService()
#
# @router.get(
#     "/aws/dashboard",
#     response_model=DashboardResponse
# )
# async def get_dashboard():
#
#     ec2_task = run_in_threadpool(
#         service.get_ec2_metrics
#     )
#
#     ecr_task = run_in_threadpool(
#         service.get_ecr_metrics
#     )
#
#     cost_task = run_in_threadpool(
#         service.get_cost_metrics
#     )
#
#     ec2, ecr, costs = await asyncio.gather(
#         ec2_task,
#         ecr_task,
#         cost_task,
#     )
#
#     return DashboardResponse(
#         ec2=ec2,
#         ecr=ecr,
#         costs=costs,
#     )