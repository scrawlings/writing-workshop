from datetime import datetime

from sqlmodel import Field, SQLModel

from writing_workspace.clock import utc_now


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    password_hash: str


class Session(SQLModel, table=True):
    """See CONTEXT.md's `Session` entry and ADR-0001: a server-tracked record
    of a logged-in state, looked up on every authenticated request."""

    token_hash: str = Field(primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=utc_now)
    expires_at: datetime
    revoked_at: datetime | None = Field(default=None)
