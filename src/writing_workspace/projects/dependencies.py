from fastapi import Depends, HTTPException, status

from writing_workspace.db import DbSession, get_session
from writing_workspace.projects.models import Project
from writing_workspace.projects.service import get_project


def project_or_404(project_id: int, db: DbSession = Depends(get_session)) -> Project:
    project = get_project(db, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project
