from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models import APICheckResult


router = APIRouter(prefix="/checks", tags=["Checks"])

@router.get("/")
def get_checks(db: Session = Depends(get_db)):
    stmt = select(APICheckResult).order_by(APICheckResult.checked_at.desc())
    health_obj_list = db.scalars(stmt).all()
    return health_obj_list


