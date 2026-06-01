"""Hello Deploy - FastAPI Application Entry Point

Run with:
    uvicorn main:app --reload

Or from parent directory:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.apis.hello import router as hello_router
from app.apis.ping import router as ping_router
from app.apis.health import router as health_router
#from app.apis.metrics import router as metrics_router

# ── Create FastAPI application ───────────────────────────────────────────
app: FastAPI = FastAPI(
    title="Hello Deploy",
    version="1.0.0",
    description="Minimal FastAPI microservice for deployment practice",
)

# ── CORS Middleware ──────────────────────────────────────────────────────
# TODO move to NGINX
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register API Routers ─────────────────────────────────────────────────
app.include_router(hello_router)
app.include_router(ping_router)
app.include_router(health_router)
#app.include_router(metrics_router)