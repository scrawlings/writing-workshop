from fastapi.testclient import TestClient


def _login(client: TestClient, seeded_user: dict[str, str]) -> None:
    response = client.post("/api/auth/login", json=seeded_user)
    assert response.status_code == 204


def test_project_list_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/projects")

    assert response.status_code == 401


def test_creating_a_project_requires_authentication(client: TestClient) -> None:
    response = client.post("/api/projects", json={"title": "My Essay"})

    assert response.status_code == 401


def test_create_project_creates_the_project_and_an_empty_text_document(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)

    create_response = client.post("/api/projects", json={"title": "My Essay"})
    assert create_response.status_code == 201
    project = create_response.json()
    assert project["title"] == "My Essay"

    document_response = client.get(f"/api/projects/{project['id']}/document")
    assert document_response.status_code == 200
    document = document_response.json()
    assert document["body"] == ""
    assert document["format"] == "text"


def test_project_list_shows_created_projects(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    client.post("/api/projects", json={"title": "First"})
    client.post("/api/projects", json={"title": "Second"})

    response = client.get("/api/projects")

    assert response.status_code == 200
    titles = {project["title"] for project in response.json()}
    assert titles == {"First", "Second"}


def test_renaming_a_project_updates_its_title_in_the_list(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project = client.post("/api/projects", json={"title": "Original"}).json()

    rename_response = client.patch(f"/api/projects/{project['id']}", json={"title": "Renamed"})
    assert rename_response.status_code == 200
    assert rename_response.json()["title"] == "Renamed"

    titles = {p["title"] for p in client.get("/api/projects").json()}
    assert titles == {"Renamed"}


def test_renaming_a_nonexistent_project_returns_404(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)

    response = client.patch("/api/projects/999999", json={"title": "Whatever"})

    assert response.status_code == 404


def test_deleting_a_project_removes_it_from_the_list(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project = client.post("/api/projects", json={"title": "Doomed"}).json()

    delete_response = client.delete(f"/api/projects/{project['id']}")
    assert delete_response.status_code == 204

    assert client.get("/api/projects").json() == []


def test_deleting_a_project_also_removes_its_document(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project = client.post("/api/projects", json={"title": "Doomed"}).json()

    client.delete(f"/api/projects/{project['id']}")

    response = client.get(f"/api/projects/{project['id']}/document")
    assert response.status_code == 404


def test_deleting_a_nonexistent_project_returns_404(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)

    response = client.delete("/api/projects/999999")

    assert response.status_code == 404


def test_document_endpoints_require_authentication(client: TestClient) -> None:
    get_response = client.get("/api/projects/1/document")
    put_response = client.put("/api/projects/1/document", json={"body": "hello"})

    assert get_response.status_code == 401
    assert put_response.status_code == 401


def test_getting_the_document_of_a_nonexistent_project_returns_404(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)

    response = client.get("/api/projects/999999/document")

    assert response.status_code == 404


def test_updating_the_document_persists_the_new_text(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project = client.post("/api/projects", json={"title": "Essay"}).json()

    update_response = client.put(
        f"/api/projects/{project['id']}/document", json={"body": "Once upon a time..."}
    )

    assert update_response.status_code == 200
    assert update_response.json()["body"] == "Once upon a time..."


def test_reloading_the_document_shows_the_most_recently_saved_text(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project = client.post("/api/projects", json={"title": "Essay"}).json()
    client.put(f"/api/projects/{project['id']}/document", json={"body": "First draft"})
    client.put(f"/api/projects/{project['id']}/document", json={"body": "Second draft"})

    response = client.get(f"/api/projects/{project['id']}/document")

    assert response.json()["body"] == "Second draft"
