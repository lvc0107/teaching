from fastapi import APIRouter

router = APIRouter(tags=["ping"])

_state = {"count": 0}


@router.get("/ping")
def ping():
    _state["count"] += 1
    return {
        "invocations": _state["count"],
        "message": f"This endpoint has been called {_state['count']} time(s).",
    }