import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.api.role_router import router as role_router
from app.api.user_router import router as user_router
from app.api.auth_router import router as auth_router
from app.api.server_router import (
    router as server_router
)

from app.api.action_router import router as action_router
from app.api.group_router import router as group_router
from app.db.database import SessionLocal
from app.services.action_service import fail_interrupted_actions
from app.services.scheduler import monitor_loop


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        with SessionLocal() as db:
            fail_interrupted_actions(db)
    except Exception:
        logger.exception("No se pudieron cerrar las acciones interrumpidas")
    tarea = asyncio.create_task(monitor_loop())
    yield
    tarea.cancel()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(role_router)
app.include_router(user_router)
app.include_router(auth_router)
app.include_router(server_router)
app.include_router(action_router)
app.include_router(group_router)

@app.get("/")
def root():
    return {
        "application": settings.app_name,
        "status": "running"
    }