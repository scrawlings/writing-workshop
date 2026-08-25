import getpass

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlmodel import Session as DbSession
from starlette.routing import Route

from writing_workspace import reset_password as reset_password_module
from writing_workspace.app import app
from writing_workspace.auth.service import authenticate, issue_session, resolve_session
from writing_workspace.reset_password import main, reset_password


def test_reset_password_updates_the_stored_hash(
    seeded_user: dict[str, str], db_engine: Engine
) -> None:
    with DbSession(db_engine) as db:
        reset_password(db, new_password="brand new password 123")

    with DbSession(db_engine) as db:
        authenticated = authenticate(
            db, username=seeded_user["username"], password="brand new password 123"
        )

    assert authenticated is not None


def test_reset_password_invalidates_the_old_password(
    seeded_user: dict[str, str], db_engine: Engine
) -> None:
    with DbSession(db_engine) as db:
        reset_password(db, new_password="brand new password 123")

    with DbSession(db_engine) as db:
        authenticated = authenticate(
            db, username=seeded_user["username"], password=seeded_user["password"]
        )

    assert authenticated is None


def test_reset_password_revokes_every_existing_session(
    seeded_user: dict[str, str], db_engine: Engine
) -> None:
    with DbSession(db_engine) as db:
        user = authenticate(db, username=seeded_user["username"], password=seeded_user["password"])
        assert user is not None
        _, raw_token = issue_session(db, user)

    with DbSession(db_engine) as db:
        reset_password(db, new_password="brand new password 123")

    with DbSession(db_engine) as db:
        assert resolve_session(db, raw_token) is None


def test_login_with_old_password_fails_after_reset_password_runs(
    client: TestClient, seeded_user: dict[str, str], db_engine: Engine
) -> None:
    with DbSession(db_engine) as db:
        reset_password(db, new_password="brand new password 123")

    response = client.post("/api/auth/login", json=seeded_user)

    assert response.status_code == 401


def test_reset_password_is_not_exposed_over_http() -> None:
    paths = [route.path for route in app.routes if isinstance(route, Route)]

    assert not any("reset" in path.lower() for path in paths)


def test_main_prompts_for_and_applies_the_new_password(
    seeded_user: dict[str, str],
    db_engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(reset_password_module, "engine", db_engine)
    responses = iter(["brand new password 123", "brand new password 123"])
    monkeypatch.setattr(getpass, "getpass", lambda prompt="": next(responses))

    main()

    output = capsys.readouterr().out
    assert "Password updated" in output
    assert seeded_user["username"] in output

    with DbSession(db_engine) as db:
        authenticated = authenticate(
            db, username=seeded_user["username"], password="brand new password 123"
        )
    assert authenticated is not None


def test_main_exits_without_changes_when_passwords_do_not_match(
    seeded_user: dict[str, str], db_engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(reset_password_module, "engine", db_engine)
    responses = iter(["password one", "password two"])
    monkeypatch.setattr(getpass, "getpass", lambda prompt="": next(responses))

    with pytest.raises(SystemExit):
        main()

    with DbSession(db_engine) as db:
        authenticated = authenticate(
            db, username=seeded_user["username"], password=seeded_user["password"]
        )
    assert authenticated is not None
