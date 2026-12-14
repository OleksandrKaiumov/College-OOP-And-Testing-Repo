"""Запуск тестів та збереження фактичного виводу для звіту."""

import os
import platform
import sqlite3
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent
    results = root / "results"
    results.mkdir(exist_ok=True)
    environment = (
        f"Python: {platform.python_version()}\n"
        f"Flask: {version('Flask')}\n"
        f"pytest: {version('pytest')}\n"
        f"SQLite: {sqlite3.sqlite_version}\n"
        f"Platform: {platform.platform()}\n"
    )
    (results / "environment.txt").write_text(environment, encoding="utf-8")
    print(environment, end="")
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    runs = [
        ("pytest_verbose.txt", ["-v"]),
        ("pytest_create_task.txt", ["test_app.py::test_create_task", "-v"]),
    ]
    for filename, arguments in runs:
        command = [sys.executable, "-m", "pytest", *arguments]
        completed = subprocess.run(
            command, cwd=root, env=env, capture_output=True,
            text=True, encoding="utf-8", check=False,
        )
        log = (
            f"Command: python -m pytest {' '.join(arguments)}\n\n"
            f"{completed.stdout}{completed.stderr}"
            f"\nExit code: {completed.returncode}\n"
        )
        (results / filename).write_text(log, encoding="utf-8")
        print(log, end="")
        if completed.returncode:
            raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
