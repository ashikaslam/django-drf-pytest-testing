import pytest
from rest_framework.test import APIClient
from rest_framework import status
from tasks.models import Task
from tasks.tests.factories import TaskFactory


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def task(db):
    return TaskFactory(title="Existing Task", description="Some description")


# ── POST /api/tasks/ ──────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_create_task_success(client):
    payload = {"title": "New Task", "description": "Details here", "completed": False}
    response = client.post("/api/tasks/", payload, format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["title"] == "New Task"
    assert Task.objects.count() == 1


@pytest.mark.django_db
def test_create_task_without_title_fails(client):
    response = client.post("/api/tasks/", {"description": "No title"}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "title" in response.data


@pytest.mark.django_db
def test_create_task_with_blank_title_fails(client):
    response = client.post("/api/tasks/", {"title": ""}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_task_without_description_succeeds(client):
    response = client.post("/api/tasks/", {"title": "Minimal Task"}, format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["description"] == ""


# ── GET /api/tasks/ ───────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_list_tasks_empty(client):
    response = client.get("/api/tasks/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data == []


@pytest.mark.django_db
def test_list_tasks_returns_all(client):
    TaskFactory.create_batch(3)
    response = client.get("/api/tasks/")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 3


# ── GET /api/tasks/<id>/ ──────────────────────────────────────────────────────

@pytest.mark.django_db
def test_retrieve_task_success(client, task):
    response = client.get(f"/api/tasks/{task.id}/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["title"] == task.title


@pytest.mark.django_db
def test_retrieve_nonexistent_task_returns_404(client):
    response = client.get("/api/tasks/9999/")
    assert response.status_code == status.HTTP_404_NOT_FOUND


# ── PUT /api/tasks/<id>/ ──────────────────────────────────────────────────────

@pytest.mark.django_db
def test_update_task_success(client, task):
    payload = {"title": "Updated Title", "description": "Updated", "completed": True}
    response = client.put(f"/api/tasks/{task.id}/", payload, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["title"] == "Updated Title"
    assert response.data["completed"] is True


@pytest.mark.django_db
def test_partial_update_task(client, task):
    response = client.patch(f"/api/tasks/{task.id}/", {"completed": True}, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["completed"] is True


# ── DELETE /api/tasks/<id>/ ───────────────────────────────────────────────────

@pytest.mark.django_db
def test_delete_task_success(client, task):
    response = client.delete(f"/api/tasks/{task.id}/")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert Task.objects.count() == 0


@pytest.mark.django_db
def test_delete_nonexistent_task_returns_404(client):
    response = client.delete("/api/tasks/9999/")
    assert response.status_code == status.HTTP_404_NOT_FOUND


# ── Edge Cases ────────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_create_task_title_whitespace_only_fails(client):
    response = client.post("/api/tasks/", {"title": "   "}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_task_very_long_title_fails(client):
    long_title = "a" * 256
    response = client.post("/api/tasks/", {"title": long_title}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_created_at_is_read_only(client):
    payload = {"title": "Test", "created_at": "2000-01-01T00:00:00Z"}
    response = client.post("/api/tasks/", payload, format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["created_at"] != "2000-01-01T00:00:00Z"
