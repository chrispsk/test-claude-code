"""Repository health check: warns, never fails the build.

Prints GitHub Actions ``::warning::`` annotations, which appear as yellow notes on the
pull request. Exceptions go to human review rather than a hard rule.

Checks: pull request size, file length, new dependencies, complexity creeping towards
the Ruff limit, and duplication reported by jscpd.

Usage: python scripts/repo_health.py   (set BASE_REF to compare against another branch)
"""

import json
import os
import subprocess
from pathlib import Path
from typing import Any

MAX_PR_LINES = 400
MAX_FILE_LINES = 400
COMPLEXITY_WARN = 8  # Ruff fails at 10; warn while there is still room to split.
DEPENDENCY_FILES = ("pyproject.toml", "package.json", "requirements.txt", "package-lock.json")
JSCPD_REPORT = Path("reports/jscpd/jscpd-report.json")


def run(*args: str) -> str:
    return subprocess.run(list(args), capture_output=True, text=True).stdout


def warn(message: str, file: str | None = None) -> None:
    location = f" file={file}" if file else ""
    print(f"::warning{location}::{message}")


def merge_base() -> str | None:
    base = os.environ.get("BASE_REF") or os.environ.get("GITHUB_BASE_REF") or "main"
    for ref in (f"origin/{base}", base):
        if run("git", "rev-parse", "--verify", "--quiet", ref).strip():
            return f"{ref}...HEAD"
    return None


def check_pr_size(diff_range: str) -> None:
    total = 0
    for line in run("git", "diff", "--numstat", diff_range).splitlines():
        added, deleted, _ = line.split("\t", 2)
        if added.isdigit() and deleted.isdigit():
            total += int(added) + int(deleted)
    if total > MAX_PR_LINES:
        warn(f"Large PR: {total} lines changed. Consider splitting it.")


def check_dependencies(diff_range: str) -> None:
    changed = run("git", "diff", "--name-only", diff_range).split()
    touched = sorted({f for f in changed if Path(f).name in DEPENDENCY_FILES})
    if touched:
        warn(f"Dependencies changed ({', '.join(touched)}). Check each new package is needed.")


def check_file_lengths() -> None:
    for f in run("git", "ls-files", "*.py").split():
        path = Path(f)
        if not path.is_file():
            continue
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > MAX_FILE_LINES:
            warn(f"{lines} lines. Consider splitting this file.", file=f)


def check_complexity() -> None:
    out = run(
        "ruff", "check", "--select", "C901", "--output-format", "json",
        "--config", f"lint.mccabe.max-complexity={COMPLEXITY_WARN - 1}", ".",
    )
    try:
        findings: list[dict[str, object]] = json.loads(out or "[]")
    except json.JSONDecodeError:
        return
    for item in findings:
        warn(f"Complexity approaching the limit: {item.get('message')}", file=str(item["filename"]))


def check_duplication() -> None:
    if not JSCPD_REPORT.is_file():
        return
    report: dict[str, Any] = json.loads(JSCPD_REPORT.read_text(encoding="utf-8"))
    duplicates: list[Any] = report.get("duplicates") or []
    if duplicates:
        warn(f"jscpd found {len(duplicates)} duplicated block(s). Check for reusable code.")


def main() -> int:
    diff_range = merge_base()
    if diff_range:
        check_pr_size(diff_range)
        check_dependencies(diff_range)
    else:
        print("No base branch found; skipping PR-size and dependency checks.")
    check_file_lengths()
    check_complexity()
    check_duplication()
    print("Health check complete (warnings never fail the build).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
