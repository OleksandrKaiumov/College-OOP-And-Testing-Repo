import json
import sqlite3
from contextlib import closing

import pytest

from app import export_tasks


def database_rows(db_path):
    """Незалежно читаємо фактичні записи, не викликаючи read_tasks."""
    with closing(sqlite3.connect(db_path)) as connection:
        return connection.execute(
            "SELECT id, title FROM tasks ORDER BY id"
        ).fetchall()


def exported_tasks(export_path):
    return json.loads(export_path.read_text(encoding="utf-8"))


def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    expected = {"id": 1, "title": "Вивчити pytest"}
    assert response.status_code == 201
    assert response.is_json
    assert response.get_json() == expected
    assert database_rows(db_path) == [(1, "Вивчити pytest")]
    assert exported_tasks(export_path) == [expected]


def test_get_tasks(resources):
    client, db_path, export_path = resources
    first = client.post("/tasks", json={"title": "Перше завдання"})
    second = client.post("/tasks", json={"title": "Друге завдання"})
    assert first.status_code == second.status_code == 201

    response = client.get("/tasks")

    expected = [
        {"id": 1, "title": "Перше завдання"},
        {"id": 2, "title": "Друге завдання"},
    ]
    assert response.status_code == 200
    assert response.get_json() == expected
    assert database_rows(db_path) == [(1, "Перше завдання"), (2, "Друге завдання")]
    assert exported_tasks(export_path) == expected


def test_export_empty_tasks(resources):
    client, db_path, export_path = resources
    assert not export_path.exists()

    export_tasks(db_path, export_path)

    assert export_path.is_file()
    assert exported_tasks(export_path) == []
    assert database_rows(db_path) == []
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_export_tasks_overwrites_corrupted_json(resources):
    client, db_path, export_path = resources
    response = client.post("/tasks", json={"title": "Відновити експорт"})
    assert response.status_code == 201
    expected = [{"id": 1, "title": "Відновити експорт"}]
    export_path.write_text('{"tasks": [broken', encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        exported_tasks(export_path)

    export_tasks(db_path, export_path)

    assert exported_tasks(export_path) == expected
    assert database_rows(db_path) == [(1, "Відновити експорт")]
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == expected


def test_two_tasks_keep_insertion_order(resources):
    client, db_path, export_path = resources
    # Назви навмисно мають зворотний алфавітний порядок.
    first = client.post("/tasks", json={"title": "Я створений першим"})
    second = client.post("/tasks", json={"title": "А я другим"})

    assert first.status_code == second.status_code == 201
    assert first.get_json() == {"id": 1, "title": "Я створений першим"}
    assert second.get_json() == {"id": 2, "title": "А я другим"}
    assert database_rows(db_path) == [
        (1, "Я створений першим"), (2, "А я другим")
    ]
    expected = [first.get_json(), second.get_json()]
    assert exported_tasks(export_path) == expected
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == expected


@pytest.mark.parametrize(
    "payload", [{}, {"description": "Без назви"}],
    ids=["empty-object", "other-field"],
)
def test_create_task_requires_title(resources, payload):
    client, db_path, export_path = resources

    response = client.post("/tasks", json=payload)

    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    assert database_rows(db_path) == []
    assert not export_path.exists()


@pytest.mark.parametrize(
    "title", ["", " \t\n", None, 42, True, [], {}],
    ids=["empty", "whitespace", "null", "number", "boolean", "list", "object"],
)
def test_invalid_title_preserves_existing_data(resources, title):
    client, db_path, export_path = resources
    created = client.post("/tasks", json={"title": "Зберегти дані"})
    assert created.status_code == 201
    before = export_path.read_bytes()

    response = client.post("/tasks", json={"title": title})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    assert database_rows(db_path) == [(1, "Зберегти дані")]
    assert export_path.read_bytes() == before


@pytest.mark.parametrize(
    "body", ['["task"]', '"task"', "null", '{"title":', ""],
    ids=["array", "string", "null", "malformed", "empty-body"],
)
def test_invalid_json_body(resources, body):
    client, db_path, export_path = resources

    response = client.post("/tasks", data=body, content_type="application/json")

    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    assert database_rows(db_path) == []
    assert not export_path.exists()


def test_title_is_trimmed_and_stored_as_text(resources):
    client, db_path, export_path = resources
    title = "Прочитати 'SQL'; DROP TABLE tasks; --"

    response = client.post("/tasks", json={"title": f"  {title}  "})

    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": title}
    assert database_rows(db_path) == [(1, title)]
    assert exported_tasks(export_path) == [{"id": 1, "title": title}]


def test_delete_task_removes_database_row_and_export(resources):
    client, db_path, export_path = resources
    first = client.post("/tasks", json={"title": "Видалити"})
    second = client.post("/tasks", json={"title": "Залишити"})
    assert first.status_code == second.status_code == 201
    assert database_rows(db_path) == [(1, "Видалити"), (2, "Залишити")]
    assert exported_tasks(export_path) == [first.get_json(), second.get_json()]

    response = client.delete("/tasks/1")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": 1}
    assert database_rows(db_path) == [(2, "Залишити")]
    assert exported_tasks(export_path) == [{"id": 2, "title": "Залишити"}]
    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert listed.get_json() == [{"id": 2, "title": "Залишити"}]


def test_delete_last_task_exports_empty_list(resources):
    client, db_path, export_path = resources
    created = client.post("/tasks", json={"title": "Останнє завдання"})
    assert created.status_code == 201

    response = client.delete("/tasks/1")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": 1}
    assert database_rows(db_path) == []
    assert export_path.is_file()
    assert exported_tasks(export_path) == []
    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert listed.get_json() == []


def test_delete_missing_task_preserves_data(resources):
    client, db_path, export_path = resources
    created = client.post("/tasks", json={"title": "Залишити"})
    assert created.status_code == 201
    before = export_path.read_bytes()

    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Завдання не знайдено"}
    assert database_rows(db_path) == [(1, "Залишити")]
    assert export_path.read_bytes() == before
