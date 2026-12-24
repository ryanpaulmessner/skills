## Summary

`launch.py fallback` now recognises an Antigravity build's usage limit and records when it resets. `restart` no longer relaunches on a model that's marked limited.

```diff
 launch.py switch (agy branch)
-  fallback.refusal(body)
+  fallback.refusal(body, native status.msg)        # as the Pi branch already did
 model_fallback.py
+  AGY_QUOTA       "You've reached your … quota limit"
+  AGY_QUOTA_OPTION  Add AI credits · Wait until quota resets … · Keyboard: …
+  AGY_QUOTA_TAIL  strips the upgrade URL, Error ID, menu header and option blurbs after the ⚠ line
+  reset_time      "1h54m0s" and "Resets 3:32 PM" (next local occurrence); was None
 launch.py restart (no --model)
+  restart_model(): recorded model unless limited → host default → first unlimited fallback
+  prints the choice on stderr, records "Restart model"; --model still wins
```

Tickets: sk-7r1

## Evidence

Nothing to try by hand until the next Antigravity quota.

- **Before:** on 2026-12-18:
  - `launch.py fallback sk-y8q` refused the Carbon quota with `no current provider limit error`, so the coordinator marked it by hand, with `until: null`.
  - `launch.py restart sk-y8q` then relaunched on the limited Carbon model (t2v5), which hit the quota at once.
  **After**, with the real t2v1 screen as a verbatim fixture (`builds/sk-7r1/agy-quota-screen.txt`):
  - `switch` with no native message marks `agy:gemini-4-carbon-medium` with `until` at the next 3:32 PM.
  - `startup_refusal` returns the ⚠ line.
  - This test fails without the fix.
  - The native message on its own marks the model, with `until` about 1h54m ahead.
  - The new wording in quoted text isn't taken as a limit.
  - Restart uses the default, or the first unlimited fallback. An unlimited model stays as it was, and `--model` wins.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9 (604 OK each).

## Merge Danger

**Door:** two-way

**Blast Radius:** small

- The limit patterns are wider. The guards against quoted and example text are unchanged.
- The compact-duration parsing also applies to Pi errors.
- `restart_model()` is the function sk-xr6.3 will repoint at the factory.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
