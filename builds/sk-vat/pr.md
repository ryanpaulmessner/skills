## Summary

A usage limit hit on a new build's first turn is now marked in `limited.json` straight away, so the next launch skips that model. Before, a limit was marked only when `fallback` ran on a build that had already been running. New launches kept starting on an exhausted default.

```diff
 launch.py start → confirm(address, …, ticket, model)
   startup state machine
+    (pending, error) → unconfirmed / diagnose     # an error is no longer "started", even after turn 1
   on blocked or unconfirmed:
+    model_fallback.startup_refusal(address, status)   # native error msg, else screen refusal (Pi or agy quota menu)
+    limit? → fallback.update(model, error)  # mark limited.json
+             loop.md "Usage limit" line
+             exit with the error, no retry, ticket not claimed
```

`models.md`: the template's default model (line 1 of `brief-template.md`) is the last resort, used only when no host default is set. A first-turn limit is marked and reported.

The per-repo model list first planned here was dropped after the factory spec (sk-xr6, Q8) moved per-repo model choice into the factory.

Tickets: sk-vat

## Evidence

Nothing to try by hand until the next limited default.

- **Before:** on 2026-12-18, approved work on work_mac kept launching on an exhausted default model, and this host had no `limited.json` at all, so nothing had ever been marked.
  **After:**
  - `test_startup_first_turn_usage_limit_marks_model_without_retrying`: a native `error` at turn 1 marks the model, records it, doesn't retry or claim, and the next launch skips it. It failed before the change ("0 != 1": startup falsely confirmed).
  - `test_startup_screen_refusal_and_non_limit_error`:
    - an agy quota menu in `blocked` state is marked;
    - a Pi screen refusal is marked;
    - a non-limit 401 leaves `limited.json` alone.
  - `test_startup_refusal_reads_native_error_or_screen`
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

A launch whose build shows `error` during startup now exits as unconfirmed (exit 1: inspect) instead of confirmed, and its ticket is not claimed. A limit error also marks the model on this host.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
