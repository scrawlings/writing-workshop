from fastapi.testclient import TestClient

from writing_workspace.app import app


def test_health_check_reports_ok() -> None:
    client = TestClient(app)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
