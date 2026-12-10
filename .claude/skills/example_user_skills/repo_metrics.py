"""Append a metrics snapshot (LOC, duplication %, cost per task) to docs/metrics.md.

Usage: python .claude/skills/example_user_skills/repo_metrics.py [--cost-per-task USD --tasks N]
"""

import argparse
import json
import subprocess
from datetime import date
from pathlib import Path
from typing import Any

METRICS = Path("docs/metrics.md")
JSCPD_REPORT = Path("reports/jscpd/jscpd-report.json")
HEADER = "| Date | Python LOC | Duplication % | Cost per task (USD) |\n|---|---|---|---|\n"
CODE_SUFFIXES = (".py", ".js", ".ts", ".tsx", ".jsx")


def lines_of_code() -> int:
    files = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split()
    total = 0
    for f in files:
        path = Path(f)
        if path.suffix in CODE_SUFFIXES and path.is_file():
            text = path.read_text(encoding="utf-8")
            total += sum(1 for line in text.splitlines() if line.strip())
    return total


def duplication_percent() -> str:
    if not JSCPD_REPORT.is_file():
        return "n/a (run jscpd)"
    report: dict[str, Any] = json.loads(JSCPD_REPORT.read_text(encoding="utf-8"))
    total: dict[str, Any] = report.get("statistics", {}).get("total", {})
    return f"{float(total.get('percentage', 0.0)):.2f}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cost-per-task", type=float, default=None)
    parser.add_argument("--tasks", type=int, default=None, help="tasks the cost covers")
    args = parser.parse_args()
    cost: float | None = args.cost_per_task
    cost_text = "n/a" if cost is None else f"{cost:.2f}"
    if args.tasks:
        cost_text += f" ({args.tasks} tasks)"
    if not METRICS.exists():
        METRICS.write_text("# Repository metrics\n\n" + HEADER, encoding="utf-8")
    cells = [date.today().isoformat(), str(lines_of_code()), duplication_percent(), cost_text]
    row = "| " + " | ".join(cells) + " |\n"
    with METRICS.open("a", encoding="utf-8") as fh:
        fh.write(row)
    print(row.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
