# test-claude-code

The full Stonebridge agentic coding harness (code-quality guardrails enforced by tooling, not
advice) running on a **placeholder one-file app** so every guardrail has something real to check.
Replace `src/app/main.py` with the real project when there is one.

## Quick start

```bash
pip install -e ".[dev]"
pre-commit install
pre-commit run --all-files
pytest
python -m app.main
```

## What enforces what

| Check | Tool | Runs in | Blocks the merge? |
|---|---|---|---|
| Import / architecture rules | Import Linter | pre-commit, CI | Yes |
| Function complexity and size | Ruff C90 (<=10), PLR (<=12 branches, <=50 statements) | pre-commit, CI | Yes |
| Static types | Pyright, strict mode | pre-commit, CI | Yes |
| Folder structure and committed files | `scripts/check_topology.py` | pre-commit, CI | Yes |
| Tests | pytest | CI | Yes |
| Code duplication | jscpd (`.jscpd.json`, threshold 5%) | CI | Above threshold |
| File length, new deps, PR size | `scripts/repo_health.py` | CI | No: `::warning::` only |
| Agent turns and churn | `maxTurns` in `.claude/agents/`, churn hook | Claude Code | Stops the agent |
| Guardrail files | `.github/CODEOWNERS` + `protect_guardrails.py` hook | GitHub, Claude Code | Yes |

See `.claude/` for the agents, hooks, rules and skills, and `CLAUDE.md` for how to work here.

## The placeholder app

`src/app/main.py` holds one tiny function (`greet`) and a `main()`. It is a stand-in. The
layered import contract (`api -> services -> data`) is parked in `pyproject.toml` as a trivial
placeholder until the app is split into real layers.
