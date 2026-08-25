from fastapi import Depends, HTTPException, status

from writing_workspace.db import DbSession, get_session
from writing_workspace.projects.models import Note, Project
from writing_workspace.projects.service import get_note, get_project


def project_or_404(project_id: int, db: DbSession = Depends(get_session)) -> Project:
    project = get_project(db, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def note_or_404(
    note_id: int,
    project: Project = Depends(project_or_404),
    db: DbSession = Depends(get_session),
) -> Note:
    note = get_note(db, note_id)
    if note is None or note.project_id != project.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note
