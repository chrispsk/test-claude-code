---
name: code-review
description: Review a diff for correctness and for whether it actually matches the spec. Use before opening or merging a PR, or when asked to review.
---

# Code review

1. Identify the target: `git diff main...HEAD` unless a PR, branch or path is given.
2. Find the governing spec in `docs/specs/` or the ticket text. No spec? Ask, or review against
   the PR description.
3. Spec conformance: map each behaviour statement to code and a test. List anything missing,
   extra or different.
4. Correctness: trace each changed function's paths. Look for wrong conditions, unhandled errors,
   off-by-one, mutable shared state, time-zone and encoding bugs.
5. Project rules: layers, reuse (duplication), test coverage per path, security rules.
6. Run `pre-commit run --all-files` and `pytest`; include failures verbatim.
7. Report: findings ranked most severe first, each with `path:line`, the problem, a failure
   scenario, and a suggested fix. Say "no issues found" if that is the truth.

For an independent opinion, delegate to the `code-reviewer` agent rather than reviewing your own
work.
