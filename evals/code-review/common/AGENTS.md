# Standards

These are this project's standards. Rule IDs are stable; cite them in findings.

- STD-01: Every function under `src/` declares a type for each parameter and for its return value.
- STD-02: Never use a bare `except:`. Catch the named exception you expect.
- STD-03: Library code under `src/` logs through `logging`. It never calls `print`.
- STD-04: Money is stored as integer cents. Never use floats for money.

Formatting and import order are enforced by the formatter and linter. Do not comment on them.
