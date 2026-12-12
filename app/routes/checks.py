from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import APICheckResult


router = APIRouter(prefix="/checks", tags=["Checks"])

@router.get("/")
def get_checks(db: Session = Depends(get_db)):
    return db.query(APICheckResult).all()


