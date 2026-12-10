"""Placeholder entry point, kept deliberately tiny.

Run with ``python -m app.main``. This exists only so the guardrails (ruff,
strict pyright, import-linter, jscpd, tests) have real code to check. Replace it
with the real application when there is one; split into api/services/data layers
then, and the layered import contract in pyproject.toml comes back.
"""

from __future__ import annotations


def greet(name: str) -> str:
    """Return a greeting for ``name``, falling back to ``world`` when blank."""
    cleaned = name.strip()
    return f"Hello, {cleaned or 'world'}!"


def main() -> None:
    print(greet(""))


if __name__ == "__main__":
    main()
