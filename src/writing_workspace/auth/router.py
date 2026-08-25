from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel

from writing_workspace.auth.dependencies import SESSION_COOKIE_NAME, require_session
from writing_workspace.auth.models import Session, User
from writing_workspace.auth.service import (
    authenticate,
    issue_session,
    resolve_session,
    revoke_all_sessions,
    revoke_session,
    update_password,
)
from writing_workspace.db import DbSession, get_session

router = APIRouter(prefix="/api/auth")


class LoginRequest(BaseModel):
    username: str
    password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class AuthStatus(BaseModel):
    authenticated: bool


class CurrentUser(BaseModel):
    username: str


def _set_session_cookie(response: Response, raw_token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=True,
        samesite="strict",
    )


def _current_session(request: Request, db: DbSession) -> Session | None:
    return resolve_session(db, request.cookies.get(SESSION_COOKIE_NAME))


def _current_user(session: Session, db: DbSession) -> User:
    user = db.get(User, session.user_id)
    assert user is not None, "session's user_id must reference an existing user"
    return user


@router.post("/login", status_code=status.HTTP_204_NO_CONTENT)
def login(
    credentials: LoginRequest, response: Response, db: DbSession = Depends(get_session)
) -> None:
    user = authenticate(db, username=credentials.username, password=credentials.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password"
        )

    _, raw_token = issue_session(db, user)
    _set_session_cookie(response, raw_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, db: DbSession = Depends(get_session)) -> None:
    session = _current_session(request, db)
    if session is not None:
        revoke_session(db, session)
    response.delete_cookie(SESSION_COOKIE_NAME)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    payload: ChangePasswordRequest,
    response: Response,
    session: Session = Depends(require_session),
    db: DbSession = Depends(get_session),
) -> None:
    user = _current_user(session, db)
    updated_user = update_password(
        db, user, current_password=payload.current_password, new_password=payload.new_password
    )
    if updated_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Current password is incorrect"
        )
    response.delete_cookie(SESSION_COOKIE_NAME)


@router.post("/force-logout", status_code=status.HTTP_204_NO_CONTENT)
def force_logout(
    response: Response,
    session: Session = Depends(require_session),
    db: DbSession = Depends(get_session),
) -> None:
    revoke_all_sessions(db, session.user_id)
    response.delete_cookie(SESSION_COOKIE_NAME)


@router.get("/session")
def session_status(request: Request, db: DbSession = Depends(get_session)) -> AuthStatus:
    session = _current_session(request, db)
    return AuthStatus(authenticated=session is not None)


@router.get("/me")
def me(
    session: Session = Depends(require_session), db: DbSession = Depends(get_session)
) -> CurrentUser:
    return CurrentUser(username=_current_user(session, db).username)
