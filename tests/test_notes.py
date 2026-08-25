from fastapi.testclient import TestClient


def _login(client: TestClient, seeded_user: dict[str, str]) -> None:
    response = client.post("/api/auth/login", json=seeded_user)
    assert response.status_code == 204


def _create_project(client: TestClient, title: str = "Essay") -> int:
    response = client.post("/api/projects", json={"title": title})
    project_id: int = response.json()["id"]
    return project_id


def test_notes_list_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/projects/1/notes")

    assert response.status_code == 401


def test_creating_a_note_requires_authentication(client: TestClient) -> None:
    response = client.post("/api/projects/1/notes", json={"kind": "thought", "body": "hi"})

    assert response.status_code == 401


def test_creating_a_note_requires_a_kind(client: TestClient, seeded_user: dict[str, str]) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)

    response = client.post(f"/api/projects/{project_id}/notes", json={"body": "no kind given"})

    assert response.status_code == 422


def test_creating_a_note_persists_it_with_text_format(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)

    response = client.post(
        f"/api/projects/{project_id}/notes", json={"kind": "thought", "body": "A stray idea"}
    )

    assert response.status_code == 201
    note = response.json()
    assert note["kind"] == "thought"
    assert note["body"] == "A stray idea"
    assert note["format"] == "text"
    assert note["source_url"] is None


def test_creating_a_link_note_can_carry_a_source_url(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)

    response = client.post(
        f"/api/projects/{project_id}/notes",
        json={"kind": "link", "body": "Worth reading", "source_url": "https://example.com"},
    )

    assert response.status_code == 201
    assert response.json()["source_url"] == "https://example.com"


def test_creating_a_non_link_note_ignores_a_supplied_source_url(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)

    response = client.post(
        f"/api/projects/{project_id}/notes",
        json={"kind": "todo", "body": "Finish this", "source_url": "https://example.com"},
    )

    assert response.status_code == 201
    assert response.json()["source_url"] is None


def test_note_list_shows_created_notes(client: TestClient, seeded_user: dict[str, str]) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)
    client.post(f"/api/projects/{project_id}/notes", json={"kind": "question", "body": "Why?"})
    client.post(f"/api/projects/{project_id}/notes", json={"kind": "todo", "body": "Do it"})

    response = client.get(f"/api/projects/{project_id}/notes")

    assert response.status_code == 200
    kinds = {note["kind"] for note in response.json()}
    assert kinds == {"question", "todo"}


def test_notes_are_scoped_to_their_project(client: TestClient, seeded_user: dict[str, str]) -> None:
    _login(client, seeded_user)
    project_a = _create_project(client, "Project A")
    project_b = _create_project(client, "Project B")
    client.post(f"/api/projects/{project_a}/notes", json={"kind": "thought", "body": "A's note"})

    response = client.get(f"/api/projects/{project_b}/notes")

    assert response.json() == []


def test_editing_a_note_persists_the_new_text(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)
    note = client.post(
        f"/api/projects/{project_id}/notes", json={"kind": "clipping", "body": "original"}
    ).json()

    update_response = client.put(
        f"/api/projects/{project_id}/notes/{note['id']}", json={"body": "edited text"}
    )

    assert update_response.status_code == 200
    assert update_response.json()["body"] == "edited text"

    reloaded = client.get(f"/api/projects/{project_id}/notes")
    assert reloaded.json()[0]["body"] == "edited text"


def test_deleting_a_note_removes_it_from_the_projects_notes(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)
    note = client.post(
        f"/api/projects/{project_id}/notes", json={"kind": "todo", "body": "temporary"}
    ).json()

    delete_response = client.delete(f"/api/projects/{project_id}/notes/{note['id']}")

    assert delete_response.status_code == 204
    assert client.get(f"/api/projects/{project_id}/notes").json() == []


def test_updating_a_note_from_a_different_project_returns_404(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_a = _create_project(client, "Project A")
    project_b = _create_project(client, "Project B")
    note = client.post(
        f"/api/projects/{project_a}/notes", json={"kind": "thought", "body": "A's note"}
    ).json()

    response = client.put(
        f"/api/projects/{project_b}/notes/{note['id']}", json={"body": "hijacked"}
    )

    assert response.status_code == 404


def test_deleting_a_note_from_a_different_project_returns_404(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_a = _create_project(client, "Project A")
    project_b = _create_project(client, "Project B")
    note = client.post(
        f"/api/projects/{project_a}/notes", json={"kind": "thought", "body": "A's note"}
    ).json()

    response = client.delete(f"/api/projects/{project_b}/notes/{note['id']}")

    assert response.status_code == 404


def test_deleting_a_project_also_deletes_its_notes(
    client: TestClient, seeded_user: dict[str, str]
) -> None:
    _login(client, seeded_user)
    project_id = _create_project(client)
    client.post(f"/api/projects/{project_id}/notes", json={"kind": "todo", "body": "temporary"})

    client.delete(f"/api/projects/{project_id}")

    response = client.get(f"/api/projects/{project_id}/notes")
    assert response.status_code == 404
