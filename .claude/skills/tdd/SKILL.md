---
name: tdd
description: Test-driven development. Write a failing test before the implementation. Use for every new behaviour and every bug fix.
---

# TDD

Red, green, refactor, one behaviour at a time:

1. **Red**: write one test in `tests/` for the next behaviour. Run `pytest <file>::<test>` and
   confirm it fails *for the expected reason* (not an import error or typo).
2. **Green**: write the least code that makes it pass. No speculative features.
3. **Refactor**: tidy up with all tests green: remove duplication, extract helpers,
   keep complexity <= 10. Run `pytest` and `pre-commit run --all-files`.
4. Repeat until every spec statement has a passing test.

Rules:
- One test per path through each function.
- Never change a test to match buggy code. If the test is wrong, explain why first.
- Commit at green, not at red.
