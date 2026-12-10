"""Guardrail-file protection. Runs before Edit/Write/Bash tool calls.

An agent can loosen a rule to get a passing build, so it may not edit the files
that define the rules. This is the solo-project alternative to CODEOWNERS
(GitHub does not let you approve your own pull request).

Humans change these files outside the agent, or start the session with
CLAUDE_ALLOW_GUARDRAIL_EDITS=1 set in the environment (the agent cannot set it
for the hook process).
"""

import json
import os
import re
import shlex
import sys
from pathlib import Path
from typing import Any

PROTECTED_FILES = {
    "pyproject.toml",
    ".jscpd.json",
    ".pre-commit-config.yaml",
    "scripts/check_topology.py",
    "scripts/repo_health.py",
}
PROTECTED_DIRS = (".claude/", ".github/")
PATH_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
WRITE_COMMANDS = {"rm", "mv", "cp", "tee", "truncate", "chmod", "ln", "dd", "install"}
REDIRECT = re.compile(r">>?\s*['\"]?([^\s'\";|&]+)")
INPLACE = re.compile(r"\b(sed|perl)\b[^|;&]*\s-i")
GIT_REWRITE = re.compile(r"\bgit\s+(checkout|restore|rm|mv)\b")


def project_root() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())).resolve()


def relative(path: str, root: Path) -> str | None:
    candidate = Path(path)
    resolved = (candidate if candidate.is_absolute() else root / candidate).resolve()
    try:
        return resolved.relative_to(root).as_posix()
    except ValueError:
        return None


def is_protected(rel: str | None) -> bool:
    if rel is None:
        return False
    return rel in PROTECTED_FILES or rel.startswith(PROTECTED_DIRS) or rel.rstrip("/") in {
        d.rstrip("/") for d in PROTECTED_DIRS
    }


def bash_targets(command: str) -> list[str]:
    """Best-effort list of paths a shell command may write to."""
    targets = REDIRECT.findall(command)
    segments = re.split(r"[;&|]+", command)
    for segment in segments:
        try:
            words = shlex.split(segment)
        except ValueError:
            words = segment.split()
        writes = bool(words) and (
            words[0] in WRITE_COMMANDS or INPLACE.search(segment) or GIT_REWRITE.search(segment)
        )
        if writes:
            targets.extend(w for w in words[1:] if not w.startswith("-"))
    return targets


def blocked_path(data: dict[str, Any], root: Path) -> str | None:
    tool = data.get("tool_name")
    tool_input: dict[str, Any] = data.get("tool_input", {})
    if tool in PATH_TOOLS:
        path = tool_input.get("file_path") or tool_input.get("notebook_path")
        candidates = [path] if isinstance(path, str) else []
    elif tool == "Bash":
        candidates = bash_targets(str(tool_input.get("command", "")))
    else:
        candidates = []
    for candidate in candidates:
        rel = relative(candidate, root)
        if is_protected(rel):
            return rel
    return None


def main() -> int:
    if os.environ.get("CLAUDE_ALLOW_GUARDRAIL_EDITS") == "1":
        return 0
    try:
        data: dict[str, Any] = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    rel = blocked_path(data, project_root())
    if rel is None:
        return 0
    reason = (
        f"{rel} is a protected guardrail file. Agents may not change quality rules, CI or "
        "harness configuration. If the rule is wrong, explain why and propose the change "
        "for a human to make."
    )
    output = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
