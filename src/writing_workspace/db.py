from collections.abc import Generator

from sqlmodel import Session as DbSession
from sqlmodel import SQLModel, create_engine

from writing_workspace.paths import REPO_ROOT

DB_PATH = REPO_ROOT / "writing_workspace.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL)


def get_session() -> Generator[DbSession]:
    with DbSession(engine) as session:
        yield session


__all__ = ["DATABASE_URL", "DbSession", "SQLModel", "engine", "get_session"]
