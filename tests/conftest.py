from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlmodel import Session as DbSession
from sqlmodel import SQLModel, create_engine

from writing_workspace.app import app
from writing_workspace.auth.service import create_user
from writing_workspace.db import get_session


@pytest.fixture
def db_engine(tmp_path: Path) -> Engine:
    engine = create_engine(f"sqlite:///{tmp_path}/test.db")
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def client(db_engine: Engine) -> Generator[TestClient]:
    def override_get_session() -> Generator[DbSession]:
        with DbSession(db_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def seeded_user(db_engine: Engine) -> dict[str, str]:
    credentials = {"username": "julian", "password": "correct horse battery staple"}
    with DbSession(db_engine) as session:
        create_user(session, username=credentials["username"], password=credentials["password"])
    return credentials
