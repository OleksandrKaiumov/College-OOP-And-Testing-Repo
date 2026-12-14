"""Print a workflow input passed as environment data."""

import os


if __name__ == "__main__":
    name = os.environ.get("STUDENT_NAME", "Oleksandr")
    print(f"Hello, {name}!")
