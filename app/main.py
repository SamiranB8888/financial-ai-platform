from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.endpoints.agent import router as agent_router
from app.api.v1.endpoints.documents import router as documents_router
from app.api.v1.endpoints.health import router as health_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered financial statement analysis platform",
)


app.include_router(
    health_router,
    prefix="/api/v1",
)

app.include_router(
    agent_router,
    prefix="/api/v1/agent",
)

app.include_router(
    documents_router,
    prefix="/api/v1/documents",
)

STATIC_DIR = Path(__file__).parent / "static"

app.mount(
    "/",
    StaticFiles(directory=STATIC_DIR, html=True),
    name="static",
)
