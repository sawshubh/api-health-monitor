from fastapi import FastAPI

from app.database import Base, engine
from app import models
from app.routes.checks import router as checks_router


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Health Monitor",
    description="Monitor public API availability and performance",
    version="1.0.0",
)

app.include_router(checks_router)

@app.get("/health")
async def health_check():
    return {
        "status": "running",
        "application": "API Health Monitor",
    }