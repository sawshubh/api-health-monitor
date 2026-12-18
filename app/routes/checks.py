import time
import uuid

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models import APICheckResult, CheckRuns
from app.services.health_checker import (
    get_api_urls_config_obj,
    get_api_obj_list,
    get_api_responses_obj_list
)
from ..crud import DBInterface


router = APIRouter(prefix="/checks", tags=["Checks"])

@router.get("/")
def get_checks(db: Session = Depends(get_db)):

    latest_run_stmt = select(CheckRuns.run_uuid).order_by(CheckRuns.checked_at.desc())
    run_uuid = db.scalars(latest_run_stmt).first()

    stmt = select(APICheckResult).where(APICheckResult.uuid==run_uuid).order_by(APICheckResult.name.asc())
    health_obj_list = db.scalars(stmt).all()

    return health_obj_list

@router.post("/run")
async def run_health_checks(db: Session = Depends(get_db)):

    try:

        start_run_time = time.perf_counter()

        run_uuid = uuid.uuid4()
        api_urls_config_obj = get_api_urls_config_obj()
        api_obj_list = get_api_obj_list(api_urls_config_obj)
        api_health_check_result_list = await get_api_responses_obj_list(api_obj_list)

        end_run_time = time.perf_counter()

        total_apis = len(api_health_check_result_list)
        healthy_count = sum(1 for result in api_health_check_result_list if result["is_healthy"])
        unhealthy_count = total_apis - healthy_count

        run_obj = {
            'run_uuid': run_uuid,
            'duration_ms': round((end_run_time - start_run_time) * 1000, 2),
            'healthy_count': healthy_count,
            'unhealthy_count': unhealthy_count,
            'total_apis': total_apis,
        }

        db_obj = DBInterface()

        # update result into api_check_result table
        db_obj.api_check_result.save_records(
            api_result_obj_list=api_health_check_result_list,
            run_id=run_uuid,
            db=db,
        )

        # update result into check_runs table
        db_obj.check_runs.save_records(
            run_obj=run_obj,
            db=db
        )

        # call data from db
        return JSONResponse({"status": "success", "run_obj": run_obj, "status_code": status.HTTP_200_OK})

    except Exception as e:

        print(str(e))

        return JSONResponse({"status": "error", "run_obj": {}, "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT})
