---
name: to-tickets
description: Split an approved spec into small, independently verifiable tasks with dependencies. Use after to-spec, before implementation.
---

# To tickets

Read the approved spec in `docs/specs/`. Produce tickets that each fit one atomic commit.

For each ticket write:
- **ID and title**: `T1: add deadline validation`
- **Behaviour covered**: spec statement numbers
- **Files**: expected files to touch (keep the list short; two tickets must not edit the same file
  if they will run in parallel)
- **Depends on**: ticket IDs, or "none"
- **Done when**: the specific test(s) or check(s) that pass
- **Owner**: main agent or a named subagent

Order: tests and interfaces first, then implementation, then refactors.
Mark which tickets are independent and can run in parallel.

Write them to the spec file under `## Tickets`, or to Linear/GitHub issues if that MCP is
connected and the user asks. Then hand over to `implement`.
