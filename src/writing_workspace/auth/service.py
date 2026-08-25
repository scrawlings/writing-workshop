import hashlib
import secrets
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlmodel import col, select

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


def revoke_all_sessions(db: DbSession, user_id: int) -> None:
    active_sessions = db.exec(
        select(Session).where(Session.user_id == user_id, col(Session.revoked_at).is_(None))
    ).all()
    now = utc_now()
    for session in active_sessions:
        session.revoked_at = now
        db.add(session)
    db.commit()


def force_set_password(db: DbSession, user: User, *, new_password: str) -> User:
    """Sets the password without verifying any existing credential, then revokes
    every session for the user. This is the break-glass path — used by
    `update_password` after it has verified the current password, and directly
    by the CLI reset script, which has no credential to verify."""
    assert user.id is not None, "user must be persisted to have sessions to revoke"

    user.password_hash = hash_password(new_password)
    db.add(user)
    db.commit()
    revoke_all_sessions(db, user.id)
    return user


def update_password(
    db: DbSession, user: User, *, current_password: str, new_password: str
) -> User | None:
    """Verifies `current_password`, then updates the password and revokes every
    session for the user — including the one making the request. Returns None if
    `current_password` was wrong, mirroring `authenticate`'s failure shape."""
    if not verify_password(current_password, user.password_hash):
        return None
    return force_set_password(db, user, new_password=new_password)


def user_exists(db: DbSession) -> bool:
    return db.exec(select(User)).first() is not None


def bootstrap_or_reset_password(
    db: DbSession, *, new_password: str, username: str | None = None
) -> User:
    """The break-glass CLI's entry point. If the single User row already
    exists, resets its password (`username` is ignored — there's only one
    account it could mean). If no User exists yet, creates it as the very
    first user — the app has no signup flow, so this is the only way in —
    and `username` is required in that case. Raises if more than one User
    row exists, which should never happen since nothing else can create one."""
    existing_users = db.exec(select(User)).all()

    if len(existing_users) > 1:
        raise RuntimeError("More than one user row exists — this app only supports a single user.")

    if not existing_users:
        if not username:
            raise ValueError("username is required to create the first user")
        return create_user(db, username=username, password=new_password)

    return force_set_password(db, existing_users[0], new_password=new_password)
