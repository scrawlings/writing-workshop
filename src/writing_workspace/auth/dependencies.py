from fastapi import Cookie, Depends, HTTPException, status

from writing_workspace.auth.models import Session
from writing_workspace.auth.service import resolve_session
from writing_workspace.db import DbSession, get_session

SESSION_COOKIE_NAME = "session_token"


def require_session(
    db: DbSession = Depends(get_session),
    session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
) -> Session:
    session = resolve_session(db, session_token)
    if session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return session
