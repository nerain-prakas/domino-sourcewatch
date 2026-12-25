from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.sources import router as sources_router
from app.database import DEFAULT_DATABASE_PATH, connect_database
from app.db import init_db
from app.api.planning import router as planning_router
from app.api.settings import router as settings_router


def create_app(database_path: str | Path = DEFAULT_DATABASE_PATH) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application):
        monitor = None
        if database_path == DEFAULT_DATABASE_PATH:
            from app.services.monitor import start_monitor
            monitor = start_monitor(database_path)
        yield
        if monitor is not None:
            monitor.set()

    application = FastAPI(title="Domino SourceWatch", lifespan=lifespan)
    application.state.database_path = database_path
    application.state.db_path = database_path
    init_db(database_path)
    connect_database(database_path).close()
    application.include_router(settings_router)
    application.include_router(settings_router, prefix="/api")
    @application.get("/download", include_in_schema=False)
    @application.get("/api/download", include_in_schema=False)
    def download_local():
        archive=Path(__file__).resolve().parents[2]/"release/sourcewatch-local.zip"
        if not archive.is_file():
            raise HTTPException(503,"Local download not built. Run python package_local.py on this server.")
        return FileResponse(archive,filename="SourceWatch-local.zip",media_type="application/zip")
    application.include_router(planning_router)
    application.include_router(sources_router)
    application.include_router(planning_router, prefix="/api")
    application.include_router(sources_router, prefix="/api")
    frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if (frontend_dist / "index.html").is_file():
        @application.get("/dashboard", include_in_schema=False)
        def dashboard():
            return FileResponse(frontend_dist / "index.html")
        application.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
    return application


app = create_app()
