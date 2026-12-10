---
name: to-spec
description: Turn agreed requirements into a structured specification in docs/specs/. Use after grill-with-docs, or when the user hands over settled requirements.
---

# To spec

Write `docs/specs/<yyyy-mm-dd>-<slug>.md` with exactly these sections:

1. **Problem**: one paragraph; who is affected and why it matters.
2. **Scope**: in scope / out of scope bullets.
3. **Behaviour**: numbered, testable statements ("Given X, when Y, then Z"), including errors.
4. **Interfaces**: function signatures, routes, data shapes. Name the layer each belongs to
   (api / services / data / shared package).
5. **Reuse**: entries from `docs/reuse-catalogue.md` this must use. Write "none" if none apply,
   and say why.
6. **Acceptance**: the checks that prove it works (tests, evals in `evals/`, manual steps).
7. **Risks and open questions**.

Rules: every behaviour statement must map to at least one test. No implementation detail
beyond interfaces. Keep it under two pages. Ask the user to approve it before `to-tickets`.
