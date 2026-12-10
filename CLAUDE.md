# Project instructions

Python 3.12 project carrying the full Stonebridge guardrail harness on a **placeholder
one-file app** (`src/app/main.py`). The app is intentionally trivial: it exists so the
guardrails have real code to check. Grow it into layers (`api` -> `services` -> `data`) later
and restore the layered import contract in `pyproject.toml`.

## Commands
- Setup: `pip install -e ".[dev]" && pre-commit install` (the SessionStart hook does this on the web)
- All checks: `pre-commit run --all-files` (ruff, import-linter, strict pyright, topology)
- Tests: `pytest`
- Duplication: `npx --yes jscpd@5.4.3 .`
- Health (warnings): `python scripts/repo_health.py`
- Run app: `python -m app.main`

## Architecture
- One module for now: `src/app/main.py`. No packages, no layers yet.
- When it grows: layers `app.api` -> `app.services` -> `app.data`, never the reverse; routes in
  `src/app/api/`, tests in `tests/`, migrations in `migrations/`.
- Check `docs/reuse-catalogue.md` before writing a helper; add new reusable code to it.

## Guardrails (enforced, not advisory)
- CI blocks merges on: ruff (complexity <= 10, branches <= 12, statements <= 50),
  strict pyright, import contracts, topology, tests, jscpd threshold.
- Guardrail files (`pyproject.toml`, `.jscpd.json`, `.pre-commit-config.yaml`, `.claude/`,
  `.github/`, `scripts/check_topology.py`, `scripts/repo_health.py`) are human-owned.
  A hook blocks edits. If a rule seems wrong, say why and propose the change; never work around it.
- Fix a failing check by fixing the code. Do not add `noqa` / `pyright: ignore` without a reason
  in the same line.

## Agent orchestration
- Assess whether delegation would genuinely help. Prefer one agent for simple tasks.
- Run independent research, review and testing in parallel; keep dependent tasks sequential.
- Use specialist agents (`.claude/agents/`) where their remit is relevant.
- Avoid concurrent edits to the same files. Account for additional token consumption.
- Integrate the results and verify before completion.

## Context and churn
- Keep context below ~50%. Before resetting, write state, hypotheses and remaining tasks to
  `docs/handoff.md`, then `/clear` and load only that file.
- Reference files selectively (`@path`) rather than broad searches.
- If the churn breaker fires, stop editing and write `docs/handoff.md`. Do not retry the same fix.
- On a bug, use the `diagnosing-bugs` skill instead of guessing.

## Workflow
- Larger work: `grill-with-docs` -> `to-spec` -> `to-tickets` -> `implement` (with `tdd`) -> `code-review`.
- Small atomic commits, one task each: `type(scope): summary` (feat, fix, refactor, test, docs, chore).
- Significant architecture choices get an ADR in `docs/decisions/`.
- Never commit secrets; use `.env` locally, cloud environment secrets, or GitHub Secrets.
- Turn every mistake into a harness upgrade: propose a rule, hook, skill or regression test.
