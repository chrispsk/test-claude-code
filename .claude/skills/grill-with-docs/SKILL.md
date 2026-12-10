---
name: grill-with-docs
description: Clarify requirements before any code is written, and record agreed terms and decisions. Use at the start of any non-trivial feature, or whenever a request is ambiguous.
---

# Grill with docs

Goal: no code until the requirement is unambiguous and written down.

1. Restate the request in one paragraph. Name the user, the problem and the outcome.
2. Read only what you need: `CLAUDE.md`, `docs/glossary.md` (create if missing), related ADRs in
   `docs/decisions/`, and the modules the change touches.
3. Ask questions **one at a time**, most consequential first. For each, offer your recommended
   answer so the user can just say "yes". Cover:
   - scope (what is explicitly out), inputs/outputs, error cases, edge cases
   - who and what depends on this, data and security implications
   - how we will know it works (acceptance checks, evals)
4. As terms settle, add them to `docs/glossary.md` (term: one-line definition).
5. Record each real design decision as a short ADR in `docs/decisions/` (see the template there).
6. Stop when you could write the spec without guessing. Summarise the agreed requirements and
   hand over to `to-spec`.

Do not write application code in this skill.
