# django-drf-pytest-testing

A minimal Django REST Framework project built specifically to learn and showcase **backend testing skills** — unit testing and integration testing using `pytest`.

---

## What is Testing in Backend Development?

Testing in backend development means writing code that automatically verifies your application behaves correctly. Instead of manually clicking through an app to check if things work, you write test functions that do it for you — every time, consistently.

Good tests give you:
- Confidence to refactor without breaking things
- Documentation of how your code is supposed to behave
- Early detection of bugs before they reach production

---

## Unit Testing vs Integration Testing

| | Unit Testing | Integration Testing |
|---|---|---|
| **What it tests** | A single, isolated piece of logic | Multiple components working together |
| **Example** | Does the serializer reject a blank title? | Does `POST /api/tasks/` return 201 and save to DB? |
| **Speed** | Very fast (no DB needed often) | Slightly slower (hits DB, full request cycle) |
| **Scope** | One function, one class | View + Serializer + Model + DB |

In this project:
- `test_unit.py` → tests models and serializers in isolation
- `test_integration.py` → tests full API endpoints using `APIClient`

---

## Why pytest Instead of Django's TestCase?

Django ships with `unittest.TestCase`, but `pytest` is preferred because:

- **Less boilerplate** — plain functions instead of classes
- **Better fixtures** — reusable, composable setup with `@pytest.fixture`
- **Cleaner assertions** — just use `assert`, no `assertEqual`, `assertTrue`, etc.
- **Powerful plugins** — `pytest-django`, `factory-boy`, coverage tools
- **Better output** — readable failure messages with diffs

```python
# Django TestCase style
class TaskTest(TestCase):
    def test_creation(self):
        task = Task.objects.create(title="Buy milk")
        self.assertEqual(task.completed, False)

# pytest style — cleaner
def test_creation(db):
    task = Task.objects.create(title="Buy milk")
    assert task.completed is False
```

---

## Project Structure

```
django-drf-pytest-testing/
├── core/                   # Django project config
│   ├── settings.py
│   └── urls.py
├── tasks/                  # The To-Do app
│   ├── models.py           # Task model
│   ├── serializers.py      # TaskSerializer
│   ├── views.py            # List/Create + Detail views
│   ├── urls.py             # App URL patterns
│   └── tests/
│       ├── factories.py    # factory_boy TaskFactory
│       ├── test_unit.py    # Unit tests (model + serializer)
│       └── test_integration.py  # API endpoint tests
├── pytest.ini              # pytest configuration
├── pyproject.toml          # uv dependencies
└── manage.py
```

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/tasks/` | List all tasks |
| POST | `/api/tasks/` | Create a new task |
| GET | `/api/tasks/<id>/` | Retrieve a task |
| PUT | `/api/tasks/<id>/` | Full update a task |
| PATCH | `/api/tasks/<id>/` | Partial update a task |
| DELETE | `/api/tasks/<id>/` | Delete a task |

### Task Payload

```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "completed": false
}
```

---

## Setup with uv

[uv](https://github.com/astral-sh/uv) is a fast Python package manager. This project uses it instead of pip/poetry.

### 1. Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone and install dependencies

```bash
git clone https://github.com/<your-username>/django-drf-pytest-testing.git
cd django-drf-pytest-testing
uv sync
```

### 3. Apply migrations

```bash
uv run python manage.py migrate
```

---

## Run the Development Server

```bash
uv run python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/tasks/`

---

## Run Tests

```bash
# Run all tests
uv run pytest

# Run only unit tests
uv run pytest tasks/tests/test_unit.py

# Run only integration tests
uv run pytest tasks/tests/test_integration.py

# Run with verbose output (already set in pytest.ini)
uv run pytest -v

# Stop on first failure
uv run pytest -x
```

---

## Test Structure Explained

### `factories.py` — Test Data Generation

Uses `factory_boy` to generate realistic Task objects without repeating setup code:

```python
class TaskFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Task

    title = factory.Sequence(lambda n: f"Task {n}")  # unique titles
    description = factory.Faker("sentence")           # random sentence
    completed = False
```

Usage: `TaskFactory()` creates one task, `TaskFactory.create_batch(3)` creates three.

### `test_unit.py` — Unit Tests

Tests individual components in isolation:

```python
@pytest.mark.django_db          # grants DB access for this test
def test_task_default_completed_is_false():
    task = TaskFactory()
    assert task.completed is False
```

```python
def test_serializer_blank_title_is_invalid():
    # No DB needed — just testing validation logic
    serializer = TaskSerializer(data={"title": "   "})
    assert not serializer.is_valid()
    assert "title" in serializer.errors
```

### `test_integration.py` — Integration Tests

Tests the full HTTP request/response cycle using DRF's `APIClient`:

```python
@pytest.fixture
def client():
    return APIClient()   # reusable across all tests in this file

@pytest.mark.django_db
def test_create_task_success(client):
    payload = {"title": "New Task", "completed": False}
    response = client.post("/api/tasks/", payload, format="json")

    assert response.status_code == 201          # correct HTTP status
    assert response.data["title"] == "New Task" # correct response body
    assert Task.objects.count() == 1            # actually saved to DB
```

### `pytest.ini` — Configuration

```ini
[pytest]
DJANGO_SETTINGS_MODULE = core.settings   # tells pytest which settings to use
addopts = -v --tb=short                  # verbose output, short tracebacks
```

---

## Example Test Walkthrough

Here's `test_create_task_without_title_fails` explained step by step:

```python
@pytest.mark.django_db
def test_create_task_without_title_fails(client):
    # 1. Send a POST request with no title field
    response = client.post("/api/tasks/", {"description": "No title"}, format="json")

    # 2. Expect HTTP 400 Bad Request (validation error)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

    # 3. Confirm the error is specifically about the "title" field
    assert "title" in response.data
```

This test verifies that the API correctly rejects invalid input and returns a meaningful error — not just that it "doesn't crash."

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `django` | Web framework |
| `djangorestframework` | REST API toolkit |
| `pytest` | Testing framework |
| `pytest-django` | Django integration for pytest |
| `factory-boy` | Test data factories |
