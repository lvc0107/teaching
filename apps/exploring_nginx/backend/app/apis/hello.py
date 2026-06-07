from fastapi import APIRouter
from datetime import datetime, UTC

router = APIRouter(tags=["hello"])

_state = {"started_at": datetime.now(UTC).isoformat()}


@router.get("/")
def hello():
    return {
        "message": "Hello World 🚀",
        "env": "DEV",
        "started_at": _state["started_at"],
    }