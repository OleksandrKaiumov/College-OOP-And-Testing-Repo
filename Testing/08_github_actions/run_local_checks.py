"""Run the Python commands used by the workflows and save actual output.

This script does not emulate GitHub's scheduler, jobs, actions or expressions.
"""

import os
from pathlib import Path
import subprocess
import sys


LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[1]
PREVIOUS = ROOT / "Testing" / "03_coverage"
RESULTS = LAB / "results"


def run_check(filename, args, cwd, extra_env=None):
    env = os.environ.copy()
    env.update(
        PYTHONIOENCODING="utf-8",
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        COVERAGE_FILE=str(LAB / ".coverage"),
    )
    if extra_env:
        env.update(extra_env)
    result = subprocess.run(
        [sys.executable, *args],
        cwd=cwd,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log = (
        f"Working directory: {Path(cwd).relative_to(ROOT).as_posix()}\n"
        f"Command: python {' '.join(args)}\n\n"
        f"{result.stdout}\nExit code: {result.returncode}\n"
    )
    (RESULTS / filename).write_text(log, encoding="utf-8")
    print(f"{filename}: exit code {result.returncode}")
    if result.returncode:
        raise RuntimeError(f"Check failed. See results/{filename}")
    return result.stdout


def main():
    RESULTS.mkdir(exist_ok=True)
    run_check("environment.txt", ["-m", "pip", "list", "--format=freeze"], LAB)
    with (RESULTS / "environment.txt").open("a", encoding="utf-8") as output:
        output.write(f"\nPython: {sys.version}\nPlatform: {sys.platform}\n")

    actual = run_check("previous_program.txt", ["app.py"], PREVIOUS)
    if actual.strip() != "3":
        raise AssertionError(f"Expected three angles, got {actual!r}")

    for filename, name in (
        ("greeting.txt", "Oleksandr"),
        ("greeting_literal_input.txt", 'Oleksandr; echo INJECTED $(whoami) "quoted"'),
    ):
        actual = run_check(
            filename, ["workflow_demo.py"], LAB, {"STUDENT_NAME": name}
        )
        if actual.strip() != f"Hello, {name}!":
            raise AssertionError("The input was not preserved as literal data")

    run_check(
        "flake8.txt",
        [
            "-m", "flake8", "app.py", "test_app.py", "test_unittest.py",
            str(LAB / "workflow_demo.py"), str(LAB / "run_local_checks.py"),
            "--count", "--select=E9,F63,F7,F82", "--show-source", "--statistics",
        ],
        PREVIOUS,
    )
    run_check(
        "pytest_coverage.txt",
        [
            "-m", "pytest", "-p", "pytest_cov", "test_app.py", "test_unittest.py",
            "-v", "--cov=app", "--cov-branch", "--cov-fail-under=95",
            "--cov-report=term-missing",
            "--cov-report=html:../08_github_actions/htmlcov",
            "--cov-report=xml:../08_github_actions/results/ci-coverage.xml",
        ],
        PREVIOUS,
    )
    print("All local checks passed. GitHub Actions was not executed locally.")


if __name__ == "__main__":
    main()
