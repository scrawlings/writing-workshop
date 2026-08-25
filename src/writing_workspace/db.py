from sqlmodel import SQLModel, create_engine

from writing_workspace.paths import REPO_ROOT

DB_PATH = REPO_ROOT / "writing_workspace.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL)

__all__ = ["DATABASE_URL", "SQLModel", "engine"]
