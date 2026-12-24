## Summary

After you top up a provider and the coordinator runs `reset-limit`, a build that stopped on that limit continues on the same model with `launch.py fallback <ticket>`. On 2026-12-23 the foreman coordinator found that `fallback` still answered `no unlimited fallback` after a reset. It also re-marked the model from the old error on screen, so they had to kill the terminal, resume and send the continuation by hand.

```diff
 model_fallback.py
+  reset-limit records reset_at; expired marks stay in limited.json, and limits() still returns only active ones
+  a limit error is dated (Herdr status_ms, Pi message timestamp) against the reset:
+    newer -> mark and fall back as before; older -> "cleared"; undatable -> refuse, don't guess
 launch.py fallback <ticket>
+  cleared, live Pi build      -> redeem resume, send the continuation once, same model
+  cleared, finished Pi build  -> reopen the same session on the same model
 models.md: one line, "After reset-limit"
```

Tickets: sk-xr6.90

## Evidence

- **Before:** after `reset-limit` on the only listed model, `fallback` refused with `fallback already attempted; inspect terminal before retrying`, and a reopen re-marked the model from the stale error.
- **After:** 5 `limit_cleared` tests cover:
  - a live send after redemption;
  - a reopen of a finished session on the same model;
  - a fresh limit after a reset still marking;
  - an undated error refusing;
  - provider-wide credit resets.
  All 49 fallback tests pass.
- **Not exercised live:** no real quota was exhausted. The Herdr and Pi time fields were confirmed read-only.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** `limited.json` contents and `launch.py fallback`

Active limits read the same as before. Expired entries now stay in the file, with `reset_at`. Only dispatch reads it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
