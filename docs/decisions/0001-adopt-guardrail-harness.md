# ADR 1: Adopt the Stonebridge guardrail harness on a placeholder app

Status: Accepted
Date: 2026-12-10

## Context
We want the full agentic code-quality harness (enforced by tooling, not advice) available from
the start, before there is a real application to build.

## Decision
Carry the complete harness — agents, hooks, rules, skills, ruff/pyright/import-linter, jscpd,
topology and health scripts, CI and CODEOWNERS — on a trivial one-file app (`src/app/main.py`)
that exists only to give the guardrails something real to check.

## Alternatives considered
- Harness with no code — nothing for the checks to run against; several would be no-ops.
- A full example app — more to maintain and not what this repo is for.

## Consequences
Every guardrail is live and green from day one. When the real app arrives, replace `main.py`,
split into `api`/`services`/`data`, and restore the layered import contract in `pyproject.toml`.
