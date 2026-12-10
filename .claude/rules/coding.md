# Coding rules

- Search before you write: check `docs/reuse-catalogue.md` and grep for an existing function.
  Duplication is measured by jscpd in CI.
- Keep functions small: cyclomatic complexity <= 10, <= 12 branches, <= 50 statements.
  When a function grows, split it or make it table-driven; don't add another `elif`.
- Keep files under ~400 lines; the health check warns above that.
- Full type annotations; Pyright runs in strict mode. Prefer precise types to `Any`.
- One module for now (`src/app/main.py`); when it grows, respect the layers api -> services ->
  data and keep shared packages from importing the app.
- Deep modules: expose a small interface from each package's `__init__.py`; keep helpers private.
- Explicit is better than clever. Name constants instead of using magic numbers.
- For money, dates and business rules, write a tested deterministic function; never ask a model
  to calculate.
- Don't add a dependency without saying why; the health check flags dependency changes.
