from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import APICheckResult


router = APIRouter(prefix="/api/v1")