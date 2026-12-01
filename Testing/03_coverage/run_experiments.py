"""Відтворення вимірювань зі звіту: python run_experiments.py."""

import configparser
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

import coverage
import pytest
from importlib.metadata import version


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
ENV = {
    **os.environ,
    "PYTHONUTF8": "1",
    "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    "COVERAGE_FILE": str(ROOT / ".coverage"),
}


def run(log, *arguments, expected=0):
    """Зберігає команду, її вивід та перевірений код завершення."""
    result = subprocess.run(
        [sys.executable, *arguments],
        cwd=ROOT,
        env=ENV,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    log.write("$ python " + " ".join(arguments) + "\n")
    log.write(result.stdout)
    log.write(result.stderr)
    log.write(f"Exit code: {result.returncode}\n\n")
    if result.returncode != expected:
        raise RuntimeError(f"Unexpected exit code; see {log.name}")
    return result


def measure(name, runner, config=".coveragerc", threshold=0):
    with (RESULTS / f"{name}.txt").open("w", encoding="utf-8") as log:
        run(log, "-m", "coverage", "erase")
        run(log, "-m", "coverage", "run", f"--rcfile={config}", "-m", *runner)
        run(
            log, "-m", "coverage", "report", f"--rcfile={config}",
            "-m", f"--fail-under={threshold}",
        )
        run(
            log, "-m", "coverage", "json", f"--rcfile={config}",
            f"--fail-under={threshold}", "-o", f"results/{name}.json",
        )
    data = json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))
    if set(data["files"]) != {"app.py"}:
        raise RuntimeError("Coverage must report only app.py")
    print(f"{name}: {data['totals']['percent_covered']:.2f}%")


def main():
    RESULTS.mkdir(exist_ok=True)
    (ROOT / ".tmp").mkdir(exist_ok=True)
    environment = (
        f"Python {platform.python_version()}\n"
        f"Platform: {platform.platform()}\n"
        f"pytest {pytest.__version__}\n"
        f"coverage {coverage.__version__}\n"
        f"pytest-cov {version('pytest-cov')}\n"
    )
    (RESULTS / "environment.txt").write_text(environment, encoding="utf-8")

    measure("baseline", ["pytest", "experiments/test_baseline.py", "-v"])

    # Ігноруємо позначку лише для порівняння з початковим станом.
    config = configparser.ConfigParser()
    config.read(ROOT / ".coveragerc", encoding="utf-8")
    config["report"]["exclude_lines"] = ""
    with (ROOT / ".tmp/coverage_no_exclusions.ini").open("w", encoding="utf-8") as file:
        config.write(file)
    measure(
        "before_pragma", ["pytest", "test_app.py", "-v"],
        config=".tmp/coverage_no_exclusions.ini",
    )

    measure(
        "unittest", ["unittest", "discover", "-p", "test_unittest.py", "-v"],
        threshold=95,
    )
    measure("pytest", ["pytest", "test_app.py", "-v"], threshold=95)
    measure("without_assert", ["pytest", "experiments/test_without_assert.py", "-v"])
    measure("with_assert", ["pytest", "experiments/test_with_assert.py", "-v"])

    # Усі тести проходять, але неповний набір не досягає порога 95%.
    with (RESULTS / "threshold_failure.txt").open("w", encoding="utf-8") as log:
        run(log, "-m", "coverage", "erase")
        run(
            log, "-m", "pytest", "-p", "pytest_cov", "experiments/test_baseline.py",
            "--cov=app", "--cov-branch", "--cov-fail-under=95",
            "--cov-report=term-missing", expected=1,
        )

    # Залишаємо .coverage, HTML та XML від фінального повного набору.
    with (RESULTS / "final.txt").open("w", encoding="utf-8") as log:
        run(log, "-m", "coverage", "erase")
        run(
            log, "-m", "pytest", "-p", "pytest_cov",
            "test_app.py", "test_unittest.py", "-v",
            "--cov=app", "--cov-branch", "--cov-fail-under=95",
            "--cov-report=term-missing", "--cov-report=html",
            "--cov-report=xml:results/coverage.xml",
        )
        run(log, "-m", "coverage", "report", "-m")
        run(log, "-m", "coverage", "json", "-o", "results/coverage.json")
        run(log, "app.py")
    print("Final reports: results/coverage.xml and htmlcov/index.html")


if __name__ == "__main__":
    main()
