

class AWSDashboardService:

    def get_dashboard(self):
        ...

    #     ...
    #
    # @router.get("/aws/dashboard")
    # async def get_dashboard():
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
    #     return {
    #         "ec2": ec2,
    #         "ecr": ecr,
    #         "costs": costs,
    #     }