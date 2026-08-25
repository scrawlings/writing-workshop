from fastapi import APIRouter, FastAPI
from fastapi.staticfiles import StaticFiles

from writing_workspace.paths import REPO_ROOT

FRONTEND_DIST = REPO_ROOT / "frontend" / "dist"

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def create_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    if FRONTEND_DIST.is_dir():
        app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")

    return app


app = create_app()
