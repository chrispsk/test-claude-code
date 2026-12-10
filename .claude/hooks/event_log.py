"""Agent event log (guide section 6, "Agentic Decision Logs"). Runs after every tool call.

Appends one JSON line per tool call to logs/agent-events.jsonl (git-ignored):
timestamp, session, tool, target and outcome. File contents and command output are
never logged, and commands are truncated, to limit the risk of capturing secrets.
"""

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

MAX_TARGET = 200


def target(tool_input: dict[str, Any]) -> str:
    for key in ("file_path", "notebook_path", "pattern", "url", "description"):
        value = tool_input.get(key)
        if isinstance(value, str):
            return value[:MAX_TARGET]
    return str(tool_input.get("command", ""))[:MAX_TARGET]


def main() -> int:
    try:
        data: dict[str, Any] = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    response: Any = data.get("tool_response")
    failed = isinstance(response, dict) and bool(
        response.get("is_error") or response.get("interrupted")  # pyright: ignore[reportUnknownMemberType]
    )
    event = {
        "ts": datetime.now(UTC).isoformat(),
        "session_id": data.get("session_id"),
        "tool": data.get("tool_name"),
        "target": target(data.get("tool_input", {})),
        "outcome": "error" if failed else "ok",
    }
    logs = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")) / "logs"
    try:
        logs.mkdir(exist_ok=True)
        with (logs / "agent-events.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event) + "\n")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
