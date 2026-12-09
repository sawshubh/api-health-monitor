from fastapi import FastAPI

from app.database import Base, engine
from app import models

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Health Monitor",
    description="Monitor public API availability and performance",
    version="1.0.0",
)

@app.get("/health")
async def health_check():
    return {
        "status": "running",
        "application": "API Health Monitor",
    }