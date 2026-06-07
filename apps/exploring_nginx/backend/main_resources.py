from fastapi import FastAPI

from app.apis.resources import router as resources_router


app = FastAPI(
    title="Hello Deploy — Resources Service",
    version="1.0.0",
    description="CPU, memory and network resource metrics for EC2 instances",
)

app.include_router(resources_router)

