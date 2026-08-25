from fastapi import APIRouter, FastAPI
from fastapi.staticfiles import StaticFiles

from writing_workspace.auth.router import router as auth_router
from writing_workspace.paths import REPO_ROOT
from writing_workspace.projects.router import router as projects_router

FRONTEND_DIST = REPO_ROOT / "frontend" / "dist"

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def create_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)
    app.include_router(auth_router)
    app.include_router(projects_router)

    if FRONTEND_DIST.is_dir():
        app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")

    return app


app = create_app()
