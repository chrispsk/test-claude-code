---
name: implement
description: Carry out one defined ticket or change with tests, checks and an atomic commit. Use when the work is specified; not for exploring or designing.
---

# Implement

For each ticket, in dependency order:

1. Re-read the ticket and the spec statements it covers. If anything is unclear, stop and ask.
2. Check `docs/reuse-catalogue.md` and grep for existing code you can reuse.
3. Follow the `tdd` skill: failing test first, then the smallest code that passes.
4. Run `pre-commit run --all-files` and `pytest`. Fix code until green. Never loosen a rule.
5. If the same fix fails twice, stop and switch to `diagnosing-bugs`.
6. Add new reusable helpers to `docs/reuse-catalogue.md`.
7. Commit just this ticket: `type(scope): summary [T<n>]`.

When all tickets are done, ask the `code-reviewer` agent for an independent review, address its
findings, and summarise what changed and how it was verified.
