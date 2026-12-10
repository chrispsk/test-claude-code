#!/usr/bin/env bash
# Circuit breaker for headless and CI runs (Gap 5, control 3).
# --max-turns and --max-budget-usd only work in print mode (claude -p).
#
# Usage: scripts/claude_headless.sh "task prompt" [max_turns] [max_budget_usd]
set -euo pipefail

prompt="${1:?usage: claude_headless.sh \"prompt\" [max_turns] [max_budget_usd]}"
max_turns="${2:-${CLAUDE_MAX_TURNS:-30}}"
max_budget="${3:-${CLAUDE_MAX_BUDGET_USD:-5}}"

exec claude -p "$prompt" --max-turns "$max_turns" --max-budget-usd "$max_budget"
