"""SQLModel/pyright gotchas hit repeatedly in this project — worth knowing
before touching column definitions or query filters:

- Column comparisons like `.is_(None)` need SQLModel's `col()` wrapper
  (`col(Session.revoked_at).is_(None)`, not `Session.revoked_at.is_(None)`)
  or pyright can't see the SQLAlchemy descriptor and reports a type error.
  See `auth/service.py`'s `revoke_all_sessions`.
- `Literal[...]` cannot be used as a table-column type — SQLModel raises
  `TypeError` at class-definition time. See `projects/models.py`'s
  `DEFAULT_FORMAT` docstring for the reasoning and the workaround.
"""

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
