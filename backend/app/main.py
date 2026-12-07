import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.api.role_router import router as role_router
from app.api.user_router import router as user_router
from app.api.auth_router import router as auth_router
from app.api.server_router import (
    router as server_router
)
from app.services.scheduler import monitor_loop


@asynccontextmanager
async def lifespan(app: FastAPI):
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


@app.get("/")
def root():
    return {
        "application": settings.app_name,
        "status": "running"
    }