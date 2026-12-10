"""Repository topology guard (Gap 4): where files may live and what may not be committed.

Runs in CI on every pull request and fails the build on any violation.
Adjust the patterns below when the project's real folder structure changes.

Usage: python scripts/check_topology.py
"""

import subprocess
import sys
from collections.abc import Callable
from pathlib import PurePosixPath

ROUTES_DIR = "src/app/api/"
TESTS_DIR = "tests/"
MIGRATIONS_DIR = "migrations/"

GENERATED_SUFFIXES = (".pyc", ".pyo", ".log", ".egg-info")
GENERATED_DIRS = (
    ".venv/", "venv/", "logs/", "reports/", "dist/", "build/",
    ".pytest_cache/", ".ruff_cache/", ".mypy_cache/", "node_modules/",
)
SECRET_NAMES = {".env", "credential.json", "credentials.json", "github-oidc.json"}
SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx")


def is_generated(path: str) -> bool:
    return (
        path.endswith(GENERATED_SUFFIXES)
        or "__pycache__/" in path
        or path.startswith(GENERATED_DIRS)
    )


def is_secret(path: str) -> bool:
    name = PurePosixPath(path).name
    if name.startswith(".env.") and name != ".env.example":
        return True
    return name in SECRET_NAMES or name.endswith(SECRET_SUFFIXES)


def is_misplaced_test(path: str) -> bool:
    name = PurePosixPath(path).name
    looks_like_test = name.endswith(".py") and (
        name.startswith("test_") or name.endswith("_test.py") or name == "conftest.py"
    )
    return looks_like_test and not path.startswith(TESTS_DIR)


def is_misplaced_route(path: str) -> bool:
    name = PurePosixPath(path).name
    looks_like_route = "router" in name or "routes" in name
    return path.startswith("src/") and looks_like_route and not path.startswith(ROUTES_DIR)


def is_misplaced_migration(path: str) -> bool:
    return "migration" in path.lower() and not path.startswith(MIGRATIONS_DIR)


RULES: list[tuple[Callable[[str], bool], str]] = [
    (is_generated, "Generated file committed"),
    (is_secret, "Secret or credential file committed"),
    (is_misplaced_test, f"Test outside {TESTS_DIR}"),
    (is_misplaced_route, f"Route handler outside {ROUTES_DIR}"),
    (is_misplaced_migration, f"Migration outside {MIGRATIONS_DIR}"),
]


def find_violations(files: list[str]) -> list[str]:
    return [f"{message}: {path}" for path in files for check, message in RULES if check(path)]


def tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], capture_output=True, text=True, check=True
    ).stdout
    return [f for f in out.split("\0") if f]


def main() -> int:
    errors = find_violations(tracked_files())
    print("\n".join(errors) or "Topology OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
