## Summary

`closeout.py publish` no longer fails at its last step when another coordinator command holds the owner ask lock for a moment. The lock now waits up to 60 seconds instead of 2.

```diff
 ask.py
-  checkout_lock(): repo_lock('dispatch-ask.lock', 'owner ask', 2)
+  checkout_lock(): repo_lock('dispatch-ask.lock', 'owner ask', ask_lock_timeout())   # 60s
+  DISPATCH_ASK_LOCK_TIMEOUT overrides it (tests)
```

A rerun after a late failure already skips gates recorded at the same head with the same command list. This PR adds tests for that and leaves the code as it was.

Tickets: sk-j54

## Evidence

Nothing to try by hand: it only shows when two coordinator commands overlap.

- **Before:** on 2026-12-18 `publish sk-nz8` ran its gates and pushed, then failed with `owner ask lock busy after 2s; retry` while `launch.py start` held the lock. The new test reproduces that output exactly.
  **After:**
  - `test_publish_waits_for_brief_ask_lock_at_pull_request`: another process holds the lock for 3 seconds, and publish waits, then opens the PR.
  - `test_publish_rerun_after_pull_request_lock_timeout_skips_unchanged_gates`: with the head and gate list unchanged, the rerun skips the gates. A changed head or list runs them.
  - `test_default_ask_lock_waits_60s_and_fails_with_retry_message`
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

A command that would have failed after 2 seconds now waits up to 60.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
