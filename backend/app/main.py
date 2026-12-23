from pathlib import Path

from fastapi import FastAPI

from app.api.sources import router as sources_router
from app.database import DEFAULT_DATABASE_PATH


def create_app(database_path: str | Path = DEFAULT_DATABASE_PATH) -> FastAPI:
    application = FastAPI(title="Domino SourceWatch")
    application.state.database_path = database_path
    application.include_router(sources_router)
    return application


app = create_app()
