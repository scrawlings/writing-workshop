from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlmodel import Session as DbSession
from sqlmodel import select

from writing_workspace.app import app
from writing_workspace.auth.dependencies import SESSION_COOKIE_NAME
from writing_workspace.auth.models import Session
from writing_workspace.clock import utc_now


def test_login_with_correct_credentials_issues_session_cookie(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    response = client.post("/api/auth/login", json=seeded_user)

    assert response.status_code == 204
    assert SESSION_COOKIE_NAME in response.cookies
    set_cookie = response.headers["set-cookie"]
    assert "HttpOnly" in set_cookie
    assert "Secure" in set_cookie
    assert "samesite=strict" in set_cookie.lower()


def test_login_with_correct_credentials_creates_a_session_row(
    client: TestClient, seeded_user: dict[str, str], db_engine: Engine
) -> None:
    client.post("/api/auth/login", json=seeded_user)

    with DbSession(db_engine) as db:
        sessions = db.exec(select(Session)).all()

    assert len(sessions) == 1


def test_login_with_incorrect_password_is_rejected(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": seeded_user["username"], "password": "wrong password"},
    )

    assert response.status_code == 401
    assert SESSION_COOKIE_NAME not in response.cookies


def test_login_with_incorrect_password_creates_no_session_row(
    client: TestClient, seeded_user: dict[str, str], db_engine: Engine
) -> None:
    client.post(
        "/api/auth/login",
        json={"username": seeded_user["username"], "password": "wrong password"},
    )

    with DbSession(db_engine) as db:
        sessions = db.exec(select(Session)).all()

    assert sessions == []


def test_protected_route_without_session_cookie_is_rejected(client: TestClient) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_protected_route_with_valid_session_succeeds(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    client.post("/api/auth/login", json=seeded_user)

    response = client.get("/api/auth/me")

    assert response.status_code == 200
    assert response.json() == {"username": seeded_user["username"]}


def test_session_check_reports_invalid_when_no_cookie_present(client: TestClient) -> None:
    response = client.get("/api/auth/session")

    assert response.status_code == 200
    assert response.json() == {"authenticated": False}


def test_session_check_reports_valid_after_login(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    client.post("/api/auth/login", json=seeded_user)

    response = client.get("/api/auth/session")

    assert response.json() == {"authenticated": True}


def test_session_check_reports_invalid_for_expired_session(
    client: TestClient, seeded_user: dict[str, str], db_engine: Engine
) -> None:
    client.post("/api/auth/login", json=seeded_user)

    with DbSession(db_engine) as db:
        session = db.exec(select(Session)).one()
        session.expires_at = utc_now() - timedelta(seconds=1)
        db.add(session)
        db.commit()

    response = client.get("/api/auth/session")

    assert response.json() == {"authenticated": False}


def test_logout_revokes_the_current_session(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    client.post("/api/auth/login", json=seeded_user)

    logout_response = client.post("/api/auth/logout")
    session_check = client.get("/api/auth/session")

    assert logout_response.status_code == 204
    assert session_check.json() == {"authenticated": False}


def test_logout_revoked_cookie_no_longer_authenticates_protected_routes(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    client.post("/api/auth/login", json=seeded_user)
    client.post("/api/auth/logout")

    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_logout_does_not_revoke_a_different_active_session(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    # A second TestClient against the same app represents a second device,
    # logged in as the same user, with its own independent cookie jar.
    other_device = TestClient(app, base_url="https://testserver")
    other_device.post("/api/auth/login", json=seeded_user)

    client.post("/api/auth/login", json=seeded_user)
    client.post("/api/auth/logout")

    response = other_device.get("/api/auth/me")

    assert response.status_code == 200
