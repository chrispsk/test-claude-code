from scripts.check_topology import find_violations


def test_clean_layout_passes() -> None:
    files = [
        "src/app/api/router.py",
        "tests/test_main.py",
        "tests/conftest.py",
        "migrations/0001_init.sql",
        ".env.example",
        "Working Notes.md",
    ]
    assert find_violations(files) == []


def test_generated_and_secret_files_rejected() -> None:
    errors = find_violations(
        ["src/app/__pycache__/x.pyc", "logs/run.log", ".env", ".env.prod", "credential.json"]
    )
    assert len(errors) == 5


def test_misplaced_files_rejected() -> None:
    errors = find_violations(
        ["src/app/test_thing.py", "src/app/services/router.py", "src/app/data/migration_002.py"]
    )
    assert [e.split(":")[0] for e in errors] == [
        "Test outside tests/",
        "Route handler outside src/app/api/",
        "Migration outside migrations/",
    ]
