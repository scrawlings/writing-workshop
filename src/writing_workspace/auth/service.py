import hashlib
import secrets
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlmodel import select

from writing_workspace.auth.models import Session, User
from writing_workspace.clock import utc_now
from writing_workspace.db import DbSession

SESSION_LIFETIME = timedelta(days=30)

_password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        _password_hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False
    return True


def create_user(db: DbSession, *, username: str, password: str) -> User:
    user = User(username=username, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: DbSession, *, username: str, password: str) -> User | None:
    user = db.exec(select(User).where(User.username == username)).first()
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def issue_session(db: DbSession, user: User) -> tuple[Session, str]:
    assert user.id is not None, "user must be persisted before issuing a session"

    raw_token = secrets.token_urlsafe(32)
    session = Session(
        token_hash=_hash_token(raw_token),
        user_id=user.id,
        expires_at=utc_now() + SESSION_LIFETIME,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session, raw_token


def resolve_session(db: DbSession, raw_token: str | None) -> Session | None:
    if not raw_token:
        return None

    session = db.get(Session, _hash_token(raw_token))
    if session is None:
        return None
    if session.revoked_at is not None:
        return None
    if session.expires_at < utc_now():
        return None
    return session


def revoke_session(db: DbSession, session: Session) -> None:
    session.revoked_at = utc_now()
    db.add(session)
    db.commit()
