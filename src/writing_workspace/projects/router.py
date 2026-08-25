from datetime import datetime

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from writing_workspace.auth.dependencies import require_session
from writing_workspace.db import DbSession, get_session
from writing_workspace.projects.dependencies import project_or_404
from writing_workspace.projects.models import ContentFormat, Project
from writing_workspace.projects.service import (
    create_project,
    delete_project,
    get_document,
    list_projects,
    rename_project,
    update_document,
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
