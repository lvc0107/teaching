from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    """Used by GitHub Actions and load balancers to verify the service is up."""
    return {"status": "ok!!!"}