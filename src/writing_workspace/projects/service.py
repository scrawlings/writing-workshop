from sqlmodel import select

from writing_workspace.clock import utc_now
from writing_workspace.db import DbSession
from writing_workspace.projects.models import DEFAULT_FORMAT, Document, Project


def create_project(db: DbSession, *, title: str) -> Project:
    """Creates a Project and its attendant empty Document in one step — a
    Project is never observed without its Document. Both rows are part of
    the same transaction: `flush` assigns the Project's id without ending
    the transaction, so a single `commit` persists both together."""
    project = Project(title=title)
    db.add(project)
    db.flush()

    assert project.id is not None, "project must be persisted before its Document can reference it"
    document = Document(project_id=project.id, body="", format=DEFAULT_FORMAT)
    db.add(document)

    db.commit()
    db.refresh(project)
    return project


def list_projects(db: DbSession) -> list[Project]:
    return list(db.exec(select(Project)).all())


def get_project(db: DbSession, project_id: int) -> Project | None:
    return db.get(Project, project_id)


def rename_project(db: DbSession, project: Project, *, title: str) -> Project:
    project.title = title
    project.updated_at = utc_now()
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def _document_for_project(db: DbSession, project_id: int | None) -> Document | None:
    return db.exec(select(Document).where(Document.project_id == project_id)).first()


def delete_project(db: DbSession, project: Project) -> None:
    document = _document_for_project(db, project.id)
    if document is not None:
        db.delete(document)
    db.delete(project)
    db.commit()


def get_document(db: DbSession, project: Project) -> Document:
    document = _document_for_project(db, project.id)
    assert document is not None, "every Project must have a Document"
    return document


def update_document(db: DbSession, document: Document, *, body: str) -> Document:
    document.body = body
    document.updated_at = utc_now()
    db.add(document)
    db.commit()
    db.refresh(document)
    return document
