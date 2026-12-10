"""Progress-based circuit breaker (Gap 5, control 4). Runs after every tool call.

Counts, per session:
  * total tool calls,
  * edits per file,
  * failing test runs since the last passing run (the clearest sign of churn).

At a soft limit it tells Claude to stop and write a handoff note (decision: block).
At a hard limit it ends the run (continue: false).

Limits are starting points: override with CHURN_<NAME> environment variables,
e.g. CHURN_HARD_CALLS=400. Tune after a few weeks of real sessions.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
TEST_COMMAND = re.compile(r"\b(pytest|npm (run )?test|npx (vitest|jest))\b")
TEST_FAILURE = re.compile(r"\b\d+ (failed|errors?)\b|\bFAILED\b|Tests? failed", re.IGNORECASE)
HANDOFF = "docs/handoff.md"


def limit(name: str, default: int) -> int:
    try:
        return int(os.environ.get(f"CHURN_{name}", default))
    except ValueError:
        return default


SOFT_EDITS, HARD_EDITS = limit("SOFT_EDITS", 6), limit("HARD_EDITS", 10)
SOFT_CALLS, HARD_CALLS = limit("SOFT_CALLS", 200), limit("HARD_CALLS", 300)
SOFT_FAILS, HARD_FAILS = limit("SOFT_FAILS", 4), limit("HARD_FAILS", 8)


def state_path(session_id: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", session_id) or "unknown"
    directory = Path(tempfile.gettempdir()) / "claude-churn"
    directory.mkdir(parents=True, exist_ok=True)
    return directory / f"{safe}.json"


def load_state(path: Path) -> dict[str, Any]:
    if path.exists():
        try:
            loaded: dict[str, Any] = json.loads(path.read_text())
            return loaded
        except (json.JSONDecodeError, OSError):
            pass
    return {"calls": 0, "edits": {}, "test_fails": 0}


def test_outcome(data: dict[str, Any]) -> bool | None:
    """True if a test run passed, False if it failed, None if this was not a test run."""
    command = str(data.get("tool_input", {}).get("command", ""))
    if data.get("tool_name") != "Bash" or not TEST_COMMAND.search(command):
        return None
    response = data.get("tool_response", {})
    output = json.dumps(response) if not isinstance(response, str) else response
    return not TEST_FAILURE.search(output)


def update(state: dict[str, Any], data: dict[str, Any]) -> tuple[str | None, int]:
    """Record this call in state. Returns (edited file path or None, its edit count)."""
    state["calls"] = int(state.get("calls", 0)) + 1
    passed = test_outcome(data)
    if passed is not None:
        state["test_fails"] = 0 if passed else int(state.get("test_fails", 0)) + 1
    path = data.get("tool_input", {}).get("file_path")
    if data.get("tool_name") in EDIT_TOOLS and isinstance(path, str):
        edits: dict[str, int] = state.setdefault("edits", {})
        edits[path] = edits.get(path, 0) + 1
        return path, edits[path]
    return None, 0


def stop(reason: str) -> dict[str, Any]:
    return {"continue": False, "stopReason": f"Circuit breaker: {reason} Review {HANDOFF}."}


def warn(reason: str) -> dict[str, Any]:
    return {
        "decision": "block",
        "reason": f"{reason} Stop changing code. Write the current state, hypotheses and "
        f"remaining tasks to {HANDOFF}, then ask for review.",
    }


def verdict(state: dict[str, Any], path: str | None, edits: int) -> dict[str, Any] | None:
    """Hard limits stop the run; soft limits fire once, exactly when reached."""
    calls, fails = int(state["calls"]), int(state.get("test_fails", 0))
    hard = [
        (edits >= HARD_EDITS, f"{path} edited {edits} times with no clear progress."),
        (calls >= HARD_CALLS, f"{calls} tool calls this session."),
        (fails >= HARD_FAILS, f"{fails} failing test runs in a row."),
    ]
    soft = [
        (bool(path) and edits == SOFT_EDITS, f"You have edited {path} {edits} times."),
        (calls == SOFT_CALLS, f"You have made {calls} tool calls this session."),
        (fails == SOFT_FAILS, f"The tests have failed {fails} runs in a row."),
    ]
    for hit, reason in hard:
        if hit:
            return stop(reason)
    for hit, reason in soft:
        if hit:
            return warn(reason)
    return None


def main() -> int:
    try:
        data: dict[str, Any] = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    path_file = state_path(str(data.get("session_id", "unknown")))
    state = load_state(path_file)
    path, edits = update(state, data)
    path_file.write_text(json.dumps(state))
    result = verdict(state, path, edits)
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
