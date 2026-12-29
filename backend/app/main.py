from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api_auth import require_api_key
from app.config import settings
from app.database import init_db
from app.paths import get_project_root
from app.routers import catalog, configs, jobs, proxies, settings as settings_router
from app.services.rotator import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    start_scheduler()
    yield


app = FastAPI(
    title="PROVPN API",
    version="2.0.0",
    description="Local API cho PROVPN. Header X-API-Key nếu đã bật api_key.",
    lifespan=lifespan,
)

_auth = [Depends(require_api_key)]
app.include_router(catalog.router, dependencies=_auth)
app.include_router(configs.router, dependencies=_auth)
app.include_router(proxies.router, dependencies=_auth)
app.include_router(settings_router.router, dependencies=_auth)
app.include_router(jobs.router, dependencies=_auth)

frontend_dir = get_project_root() / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")


@app.get("/")
async def root():
    index = frontend_dir / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "PROVPN API", "docs": "/docs", "health": "/health"}


@app.get("/health")
async def health():
    from app.docker_manager import docker_manager

    return {
        "status": "ok",
        "app": "PROVPN",
        "version": "2.0.0",
        "docker": docker_manager.is_available(),
        "kill_switch": bool(settings.kill_switch),
        "api_key_required": bool((settings.api_key or "").strip()),
    }
