## Summary

When `launch.py round` refuses, it leaves the loop record exactly as it was. Before, a refused round left a half-recorded state that made the retry fail.

```diff
 main() round
-  prepare_round()                 # writes brief-rN.md, Fix rounds, Brief, Report, Round HEAD, Previous terminal
-  start()                         # may refuse → loop left half-recorded, retry: "no launched terminal"
+  original, brief = prepare_round()
+  start(round_guard)              # sets committed just before the first send or hc run
+  refused before committed → restore_round(): loop bytes restored under flock, brief removed, re-raise
 prepare_round
+  loop rewrite fails after the brief was written → brief removed
```

- **Why rollback:** about 100 lines of `start()` checks run after the round is written. Moving them all before the write would duplicate them, and would touch the model selection that sk-xr6.3 was rewriting at the time.
- **Unchanged:** a refusal after the send or launch has begun is still not rolled back, so the existing retry tests hold.

Tickets: sk-69t

## Evidence

Nothing to try by hand until a round is refused.

- **Before:** on 2026-12-18, `launch.py round sk-xr6.3` was refused with `inspect docket stalled (in_review)`, after it had already recorded the round. The retry then failed with `no launched terminal`, and the coordinator fixed the loop by hand.
  **After:**
  - `test_refused_round_leaves_loop_and_brief_untouched`: on an `in_review` refusal, the loop bytes are identical, there's no `brief-r2.md`, and nothing is sent. With `turn_ended`, the same command sends, and `Fix rounds` goes from 0 to 1.
  - `test_refused_round_on_other_pickup_leaves_documents_untouched`
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9 (632 OK).

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Residual, and unlikely:
- `restore_round` writes the original bytes without checking that nothing else changed the loop in the brief gap after `start()` releases its locks.
- An agy build's worktree guard file, written before the commit point, isn't removed. It's idempotent.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
