from fastapi import FastAPI

from app.apis.loadbalancer import router as load_router


app = FastAPI(
    title="Hello Deploy — Load Experiments Service",
    version="1.0.0",
    description="Load balancing experiments and lightweight results API",
)

app.include_router(load_router)

