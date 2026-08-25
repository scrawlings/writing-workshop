"""Break-glass password reset — run directly on the host, never exposed over HTTP.

The recovery path for a forgotten password (see ADR-0001 and the spec's Out of
Scope: there is no email-based reset flow). Overwrites the single User's
password hash and revokes every active Session, so a forgotten or possibly
compromised credential can be fixed with direct access to the machine.
"""

import getpass

from sqlalchemy.exc import MultipleResultsFound, NoResultFound
from sqlmodel import select

from writing_workspace.auth.models import User
from writing_workspace.auth.service import force_set_password
from writing_workspace.db import DbSession, engine


def reset_password(db: DbSession, *, new_password: str) -> User:
    user = db.exec(select(User)).one()
    return force_set_password(db, user, new_password=new_password)


def main() -> None:
    new_password = getpass.getpass("New password: ")
    confirm_password = getpass.getpass("Confirm new password: ")
    if new_password != confirm_password:
        raise SystemExit("Passwords did not match.")

    with DbSession(engine) as db:
        try:
            user = reset_password(db, new_password=new_password)
        except NoResultFound:
            raise SystemExit("No user exists yet — nothing to reset.") from None
        except MultipleResultsFound:
            raise SystemExit(
                "More than one user row exists — this script only supports a single user."
            ) from None
        username = user.username

    print(f"Password updated for {username!r}; all sessions revoked.")


if __name__ == "__main__":
    main()
