"""Break-glass password reset / first-user bootstrap — run directly on the
host, never exposed over HTTP.

The recovery path for a forgotten password (see ADR-0001 and the spec's Out of
Scope: there is no email-based reset flow). If the single User row already
exists, overwrites its password hash and revokes every active Session. If no
User exists yet, this is also the only way to create it — the app has no
signup flow.
"""

import getpass

from writing_workspace.auth.models import User
from writing_workspace.auth.service import bootstrap_or_reset_password, user_exists
from writing_workspace.db import DbSession, engine


def reset_password(db: DbSession, *, new_password: str, username: str | None = None) -> User:
    return bootstrap_or_reset_password(db, new_password=new_password, username=username)


def main() -> None:
    with DbSession(engine) as db:
        needs_bootstrap = not user_exists(db)

    username: str | None = None
    if needs_bootstrap:
        username = input("No user exists yet. Choose a username: ").strip()
        if not username:
            raise SystemExit("Username cannot be empty.")

    new_password = getpass.getpass("New password: ")
    confirm_password = getpass.getpass("Confirm new password: ")
    if new_password != confirm_password:
        raise SystemExit("Passwords did not match.")

    with DbSession(engine) as db:
        try:
            user = reset_password(db, new_password=new_password, username=username)
        except RuntimeError as error:
            raise SystemExit(str(error)) from None
        result_username = user.username

    print(f"Password set for {result_username!r}; any existing sessions were revoked.")


if __name__ == "__main__":
    main()
