from fastapi import FastAPI, status, Request
from fastapi.responses import JSONResponse
from fastapi import Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session
from sqlalchemy import select

from app.schemas import APICheckResultResponse
from app.database import Base, engine, get_db
from app.models import APICheckResult
from app.routes.api_v1 import router as api_v1_router
from app.services.health_checker import (
    get_api_urls_config_obj,
    get_api_obj_list,
    get_api_responses_obj_list
)

from .crud import DBInterface

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Health Monitor",
    description="Monitor public API availability and performance",
    version="1.0.0",
)


app.include_router(api_v1_router)

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/app-health")
async def app_health_check():
    return {
        "status": "running",
        "application": "API Health Monitor",
    }

@app.get("/", response_model=dict, status_code=200)
def dashboard(request: Request, db: Session = Depends(get_db)):

    api_health_obj_list = get_api_health_obj_list(db)

    return templates.TemplateResponse(
            request, "dashboard.html", {"api_healths": api_health_obj_list}
        )

# @app.get("/api-health-check", response_model=list[APICheckResultResponse])
# async def api_health_check(db: Session = Depends(get_db)):

#     try:

#         api_urls_config_obj = get_api_urls_config_obj()
#         api_obj_list = get_api_obj_list(api_urls_config_obj)
#         api_health_check_result_list = await get_api_responses_obj_list(api_obj_list)

#         # update result into db
#         db_resp_obj = DBInterface().create_records(
#             api_result_obj_list=api_health_check_result_list,
#             db=db,
#         )

#         if not db_resp_obj["is_saved"]:
#             return JSONResponse({"status": "error", "data_list": "", "status_code": status.HTTP_206_PARTIAL_CONTENT}) # need to return error response

#         # call data from db
#         return JSONResponse({"status": "success", "data_list": "", "status_code": status.HTTP_200_OK})

#     except Exception as e:

#         print(str(e))
#         return JSONResponse({"status": "error", "data_list": "", "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT})


def get_api_health_obj_list(db):

    stmt = select(APICheckResult).order_by(APICheckResult.checked_at.desc())
    health_obj_list = db.scalars(stmt).all()

    return health_obj_list
