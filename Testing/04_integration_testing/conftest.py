import pytest

from app import create_app


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client, db_path, export_path
