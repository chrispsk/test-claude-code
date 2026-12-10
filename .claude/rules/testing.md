# Testing rules

- Tests live in `tests/` only (topology check). Name files `test_<module>.py`.
- New behaviour gets a test first (see the `tdd` skill). Bug fixes start with a failing
  regression test.
- Aim for one test per path through a function: complexity N needs at least N tests.
- Tests must be deterministic: inject time (`now=`), randomness and I/O.
- Never delete, skip or weaken a test to get a green build. If a test is wrong, say so and
  explain why before changing it.
- Run `pytest` after any change to `src/` or `packages/`, and before every commit.
- Repeated failing runs trip the churn breaker; after two failed fixes, switch to the
  `diagnosing-bugs` skill.
