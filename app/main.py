from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


from app.database import Base, engine
from app.routes.api_v1 import router as api_v1_router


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
def dashboard(request: Request):

    return templates.TemplateResponse(
            request, "dashboard.html", {"api_healths": []}
        )
