import pytest
from tasks.models import Task
from tasks.serializers import TaskSerializer
from tasks.tests.factories import TaskFactory


# ── Model Tests ──────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_task_creation():
    task = Task.objects.create(title="Buy groceries")
    assert task.id is not None
    assert task.completed is False
    assert task.created_at is not None


@pytest.mark.django_db
def test_task_str():
    task = TaskFactory(title="Write tests")
    assert str(task) == "Write tests"


@pytest.mark.django_db
def test_task_default_completed_is_false():
    task = TaskFactory()
    assert task.completed is False


@pytest.mark.django_db
def test_task_can_be_marked_completed():
    task = TaskFactory(completed=False)
    task.completed = True
    task.save()
    task.refresh_from_db()
    assert task.completed is True


# ── Serializer Tests ──────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_serializer_valid_data():
    data = {"title": "Learn Django", "description": "Study DRF", "completed": False}
    serializer = TaskSerializer(data=data)
    assert serializer.is_valid()


def test_serializer_missing_title():
    serializer = TaskSerializer(data={"description": "No title here"})
    assert not serializer.is_valid()
    assert "title" in serializer.errors


def test_serializer_blank_title_is_invalid():
    serializer = TaskSerializer(data={"title": "   "})
    assert not serializer.is_valid()
    assert "title" in serializer.errors


@pytest.mark.django_db
def test_serializer_read_only_fields():
    task = TaskFactory()
    serializer = TaskSerializer(task)
    data = serializer.data
    assert "id" in data
    assert "created_at" in data


@pytest.mark.django_db
def test_serializer_description_is_optional():
    serializer = TaskSerializer(data={"title": "No description task"})
    assert serializer.is_valid(), serializer.errors
