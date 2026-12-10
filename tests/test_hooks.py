"""The Claude Code hooks are guardrails too, so they get tests."""

import json
import os
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / ".claude" / "hooks"


def run_hook(name: str, payload: dict[str, Any], **env: str) -> dict[str, Any] | None:
    result = subprocess.run(
        [sys.executable, str(HOOKS / name)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT), **env},
    )
    out = result.stdout.strip()
    return json.loads(out) if out else None


def edit(session: str, path: str) -> dict[str, Any] | None:
    payload = {"session_id": session, "tool_name": "Edit", "tool_input": {"file_path": path}}
    return run_hook("churn_breaker.py", payload)


def test_churn_soft_then_hard_limit_on_edits() -> None:
    session = f"test-{uuid.uuid4()}"
    results = [edit(session, "src/app/main.py") for _ in range(10)]
    assert results[:5] == [None] * 5
    assert results[5] is not None and results[5]["decision"] == "block"
    assert results[6] is None
    assert results[9] is not None and results[9]["continue"] is False


def test_churn_counts_failing_test_runs_and_resets_on_pass() -> None:
    session = f"test-{uuid.uuid4()}"

    def pytest_run(output: str) -> dict[str, Any] | None:
        payload = {
            "session_id": session,
            "tool_name": "Bash",
            "tool_input": {"command": "pytest -q"},
            "tool_response": {"stdout": output},
        }
        return run_hook("churn_breaker.py", payload, CHURN_SOFT_FAILS="2", CHURN_HARD_FAILS="3")

    assert pytest_run("1 failed, 3 passed") is None
    soft = pytest_run("1 failed, 3 passed")
    assert soft is not None and soft["decision"] == "block"
    assert pytest_run("4 passed") is None  # progress resets the counter
    assert pytest_run("2 failed") is None


def deny_reason(tool: str, tool_input: dict[str, str]) -> str | None:
    payload = {"session_id": "x", "tool_name": tool, "tool_input": tool_input}
    out = run_hook("protect_guardrails.py", payload)
    return out["hookSpecificOutput"]["permissionDecisionReason"] if out else None


def test_protect_blocks_guardrail_edits() -> None:
    assert deny_reason("Edit", {"file_path": str(ROOT / "pyproject.toml")})
    assert deny_reason("Write", {"file_path": ".claude/settings.json"})
    assert deny_reason("Write", {"file_path": ".github/workflows/ci.yml"})
    assert deny_reason("Bash", {"command": "sed -i 's/10/50/' pyproject.toml"})
    assert deny_reason("Bash", {"command": "echo '{}' > .jscpd.json"})
    assert deny_reason("Bash", {"command": "rm -rf .claude/hooks"})


def test_protect_allows_normal_work() -> None:
    assert deny_reason("Edit", {"file_path": str(ROOT / "src/app/main.py")}) is None
    assert deny_reason("Bash", {"command": "cat pyproject.toml"}) is None
    redirect_elsewhere = "ruff check --config pyproject.toml . > out.txt"
    assert deny_reason("Bash", {"command": redirect_elsewhere}) is None
    assert deny_reason("Bash", {"command": "git add .claude/ && git status"}) is None


def test_protect_override_env() -> None:
    payload = {"session_id": "x", "tool_name": "Edit", "tool_input": {"file_path": ".jscpd.json"}}
    assert run_hook("protect_guardrails.py", payload, CLAUDE_ALLOW_GUARDRAIL_EDITS="1") is None


def test_hooks_ignore_malformed_input() -> None:
    for name in ("churn_breaker.py", "protect_guardrails.py", "event_log.py"):
        result = subprocess.run(
            [sys.executable, str(HOOKS / name)], input="not json", capture_output=True, text=True
        )
        assert result.returncode == 0
