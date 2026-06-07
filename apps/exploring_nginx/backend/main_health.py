from fastapi import FastAPI

from app.apis.health import router as health_router
from app.apis.ping import router as ping_router


app = FastAPI(
    title="Hello Deploy — Health Service",
    version="1.0.0",
    description="Health and operational endpoints (includes docs)",
)

# Register routers (health + light operational endpoints)
app.include_router(health_router)
app.include_router(ping_router)

