from fastapi import APIRouter

from app.routes.checks import router as checks_router

router = APIRouter(prefix="/api/v1")

router.include_router(checks_router)