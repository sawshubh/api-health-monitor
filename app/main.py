from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.schemas import APICheckResultResponse
from app.database import Base, engine
from app import models
from app.routes.checks import router as checks_router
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

app.include_router(checks_router)

@app.get("/app-health")
async def app_health_check():
    return {
        "status": "running",
        "application": "API Health Monitor",
    }

@app.get("/api-health-check", response_model=list[APICheckResultResponse])
async def api_health_check():

    api_urls_config_obj = get_api_urls_config_obj()
    api_obj_list = get_api_obj_list(api_urls_config_obj)
    api_health_check_result_list = await get_api_responses_obj_list(api_obj_list)

    # update result into db

    db_resp_obj = DBInterface().save_all_recs(
        api_result_obj_list=api_health_check_result_list
    )

    if not db_resp_obj["is_saved"]:
        return JSONResponse() # need to return error response

    # call data from db


    return JSONResponse(api_health_check_result_list)
