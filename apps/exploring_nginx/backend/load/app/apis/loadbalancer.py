from fastapi import APIRouter

router = APIRouter(prefix="/api/load", tags=["load"])


@router.get("/experiments")
async def get_load_experiments():
    """
    Return a short summary of load-balancing experiments and their status.

    This endpoint is intentionally lightweight — for detailed ELB/ALB metrics
    use CloudWatch or the resources endpoint that integrates CloudWatch data.
    """
    return {
        "experiments": [
            {"name": "round_robin_test", "status": "ready", "description": "Send traffic across backend instances and measure distribution."},
            {"name": "sticky_session_test", "status": "not_started", "description": "Evaluate session stickiness under high concurrency."},
        ]
    }

