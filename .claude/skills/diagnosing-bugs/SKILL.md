---
name: diagnosing-bugs
description: Investigate a defect systematically instead of guessing at fixes. Use for any bug, regression, flaky test, or when a fix has failed twice.
---

# Diagnosing bugs

Do not edit application code until step 4.

1. **Reproduce**: get an exact command that shows the failure. Capture the actual vs expected
   output. If you cannot reproduce it, say so and gather more information.
2. **Pin it**: write the smallest failing test in `tests/` that shows the bug.
3. **Hypothesise**: list 2-4 candidate causes, each with a cheap test that would rule it in or out
   (a print, a breakpoint, `git bisect`, a narrower test). Run them, cheapest first.
   Record what you ruled out in `docs/handoff.md` so the work survives a context reset.
4. **Fix the cause**, not the symptom. One change at a time.
5. **Verify**: the new test passes, the full suite passes, `pre-commit` passes.
6. **Harden**: ask whether a rule, hook or test would have caught this earlier and propose it.

If three hypotheses fail, stop and write `docs/handoff.md` with the evidence; ask for review.
