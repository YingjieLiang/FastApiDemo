from fastapi.testclient import TestClient


def test_create_and_get_task(client: TestClient) -> None:
    create_resp = client.post(
        "/api/v1/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Build a clean CRUD demo",
            "priority": 1,
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["id"] == 1
    assert created["title"] == "Learn FastAPI"
    assert created["description"] == "Build a clean CRUD demo"
    assert created["status"] == "todo"
    assert created["priority"] == 1
    assert "created_at" in created
    assert "updated_at" in created

    get_resp = client.get(f"/api/v1/tasks/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Learn FastAPI"


def test_create_task_validation_errors(client: TestClient) -> None:
    empty_title = client.post("/api/v1/tasks", json={"title": ""})
    assert empty_title.status_code == 422

    bad_priority = client.post("/api/v1/tasks", json={"title": "Invalid", "priority": 10})
    assert bad_priority.status_code == 422


def test_list_tasks_filter_search_and_pagination(client: TestClient) -> None:
    payloads = [
        {"title": "Read FastAPI docs", "description": "Dependencies", "status": "todo", "priority": 2},
        {"title": "Write pytest cases", "description": "Use TestClient", "status": "in_progress", "priority": 1},
        {"title": "Deploy FastAPI app", "description": "Uvicorn server", "status": "done", "priority": 3},
    ]
    for item in payloads:
        resp = client.post("/api/v1/tasks", json=item)
        assert resp.status_code == 201

    all_resp = client.get("/api/v1/tasks")
    assert all_resp.status_code == 200
    assert all_resp.json()["total"] == 3
    assert len(all_resp.json()["items"]) == 3

    status_resp = client.get("/api/v1/tasks", params={"status": "in_progress"})
    assert status_resp.status_code == 200
    assert status_resp.json()["total"] == 1
    assert status_resp.json()["items"][0]["title"] == "Write pytest cases"

    search_resp = client.get("/api/v1/tasks", params={"q": "fastapi"})
    assert search_resp.status_code == 200
    assert search_resp.json()["total"] == 2

    page_resp = client.get("/api/v1/tasks", params={"skip": 1, "limit": 1})
    assert page_resp.status_code == 200
    page_body = page_resp.json()
    assert page_body["total"] == 3
    assert page_body["skip"] == 1
    assert page_body["limit"] == 1
    assert len(page_body["items"]) == 1


def test_update_and_delete_task(client: TestClient) -> None:
    create_resp = client.post("/api/v1/tasks", json={"title": "Initial task", "priority": 4})
    task_id = create_resp.json()["id"]

    patch_resp = client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"status": "done", "priority": 1},
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["title"] == "Initial task"
    assert updated["status"] == "done"
    assert updated["priority"] == 1

    delete_resp = client.delete(f"/api/v1/tasks/{task_id}")
    assert delete_resp.status_code == 204

    missing_resp = client.get(f"/api/v1/tasks/{task_id}")
    assert missing_resp.status_code == 404
    assert missing_resp.json() == {
        "error": {
            "code": "task_not_found",
            "message": f"Task {task_id} not found",
        }
    }


def test_get_nonexistent_task_returns_404(client: TestClient) -> None:
    resp = client.get("/api/v1/tasks/9999")
    assert resp.status_code == 404
    assert resp.json() == {
        "error": {
            "code": "task_not_found",
            "message": "Task 9999 not found",
        }
    }
