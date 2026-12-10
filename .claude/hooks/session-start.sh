#!/bin/bash
# SessionStart hook: install dev tooling and the pre-commit git hook.
# Pre-commit is not installed by default in Claude Code web sessions.
set -euo pipefail

cd "${CLAUDE_PROJECT_DIR:-.}"

# Dependency installs only in Claude Code cloud sessions; local developers manage
# their own virtualenv.
if [ "${CLAUDE_CODE_REMOTE:-}" = "true" ]; then
  # Skip the install unless something that decides it changed since the last success.
  pyhashes="$(python3 -I -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/.session-start.sha256"
  if ! sha256sum --check --status "$pyhashes" 2>/dev/null; then
    rm -f "$pyhashes"
    python3 -m pip install -q --disable-pip-version-check -e ".[dev]"
    python3 -m pre_commit install-hooks
    sha256sum .claude/hooks/session-start.sh pyproject.toml .pre-commit-config.yaml \
      > "$pyhashes" 2>/dev/null || rm -f "$pyhashes"
  fi
fi

# Every session: make sure the git pre-commit hook is wired up (idempotent, fast).
if [ -d .git ] && python3 -c 'import pre_commit' 2>/dev/null; then
  python3 -m pre_commit install >/dev/null
fi
