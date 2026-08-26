from datetime import datetime

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, model_validator

from writing_workspace.auth.dependencies import require_session
from writing_workspace.db import DbSession, get_session
from writing_workspace.projects.dependencies import note_or_404, project_or_404
from writing_workspace.projects.models import ContentFormat, Note, NoteKind, Project
from writing_workspace.projects.service import (
    create_note,
    create_project,
    delete_note,
    delete_project,
    get_document,
    list_notes,
    list_projects,
    rename_project,
    update_document,
    update_note,
)

router = APIRouter(prefix="/api/projects", dependencies=[Depends(require_session)])


class ProjectSummary(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class CreateProjectRequest(BaseModel):
    title: str


class RenameProjectRequest(BaseModel):
    title: str


class DocumentResponse(BaseModel):
    body: str
    format: ContentFormat
    updated_at: datetime


class UpdateDocumentRequest(BaseModel):
    body: str


class NoteResponse(BaseModel):
    id: int
    kind: NoteKind
    source_url: str | None
    body: str
    format: ContentFormat
    created_at: datetime
    updated_at: datetime


class CreateNoteRequest(BaseModel):
    kind: NoteKind
    body: str = ""
    source_url: str | None = None

    @model_validator(mode="after")
    def _clear_source_url_unless_link(self) -> CreateNoteRequest:
        """`source_url` is only ever meaningful for `link`-kind Notes — see
        CONTEXT.md's `Note` entry. Enforced here, at the API boundary, so
        `create_note` can trust the value it's given."""
        if self.kind != "link":
            self.source_url = None
        return self


class UpdateNoteRequest(BaseModel):
    body: str


@router.get("")
def list_projects_route(db: DbSession = Depends(get_session)) -> list[ProjectSummary]:
    return [
        ProjectSummary.model_validate(project, from_attributes=True)
        for project in list_projects(db)
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_project_route(
    payload: CreateProjectRequest, db: DbSession = Depends(get_session)
) -> ProjectSummary:
    project = create_project(db, title=payload.title)
    return ProjectSummary.model_validate(project, from_attributes=True)


@router.patch("/{project_id}")
def rename_project_route(
    payload: RenameProjectRequest,
    project: Project = Depends(project_or_404),
    db: DbSession = Depends(get_session),
) -> ProjectSummary:
    project = rename_project(db, project, title=payload.title)
    return ProjectSummary.model_validate(project, from_attributes=True)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project_route(
    project: Project = Depends(project_or_404), db: DbSession = Depends(get_session)
) -> None:
    delete_project(db, project)


@router.get("/{project_id}/document")
def get_document_route(
    project: Project = Depends(project_or_404), db: DbSession = Depends(get_session)
) -> DocumentResponse:
    document = get_document(db, project)
    return DocumentResponse.model_validate(document, from_attributes=True)


@router.put("/{project_id}/document")
def update_document_route(
    payload: UpdateDocumentRequest,
    project: Project = Depends(project_or_404),
    db: DbSession = Depends(get_session),
) -> DocumentResponse:
    document = get_document(db, project)
    document = update_document(db, document, body=payload.body)
    return DocumentResponse.model_validate(document, from_attributes=True)


@router.get("/{project_id}/notes")
def list_notes_route(
    project: Project = Depends(project_or_404), db: DbSession = Depends(get_session)
) -> list[NoteResponse]:
    return [
        NoteResponse.model_validate(note, from_attributes=True) for note in list_notes(db, project)
    ]


@router.post("/{project_id}/notes", status_code=status.HTTP_201_CREATED)
def create_note_route(
    payload: CreateNoteRequest,
    project: Project = Depends(project_or_404),
    db: DbSession = Depends(get_session),
) -> NoteResponse:
    note = create_note(
        db, project, kind=payload.kind, body=payload.body, source_url=payload.source_url
    )
    return NoteResponse.model_validate(note, from_attributes=True)


@router.put("/{project_id}/notes/{note_id}")
def update_note_route(
    payload: UpdateNoteRequest,
    note: Note = Depends(note_or_404),
    db: DbSession = Depends(get_session),
) -> NoteResponse:
    note = update_note(db, note, body=payload.body)
    return NoteResponse.model_validate(note, from_attributes=True)


@router.delete("/{project_id}/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note_route(
    note: Note = Depends(note_or_404), db: DbSession = Depends(get_session)
) -> None:
    delete_note(db, note)
