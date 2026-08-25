from datetime import datetime
from typing import Literal

from sqlmodel import Field, SQLModel

from writing_workspace.clock import utc_now

ContentFormat = Literal["text", "markdown"]
"""See CONTEXT.md's `Format` entry: `text` today, `markdown` a planned future
value on the same field — no `markdown` behaviour is built yet."""

DEFAULT_FORMAT: ContentFormat = "text"
"""SQLModel can't map `Literal[...]` to a SQL column type, so the `Document.format`
column itself stays a plain `str` — `ContentFormat` is used at the API boundary
(response models) instead, where Pydantic has no such restriction."""


class Project(SQLModel, table=True):
    """See CONTEXT.md's `Project` entry: a top-level container for one piece
    of writing, with exactly one Document plus its supporting Notes."""

    id: int | None = Field(default=None, primary_key=True)
    title: str
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class Document(SQLModel, table=True):
    """See CONTEXT.md's `Document` entry: the composition being drafted
    within a Project. One-to-one with its Project — enforced here by the
    unique constraint on `project_id`, and by the service layer always
    creating both together."""

    id: int | None = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id", unique=True)
    body: str = Field(default="")
    format: str = Field(default=DEFAULT_FORMAT)
    updated_at: datetime = Field(default_factory=utc_now)
