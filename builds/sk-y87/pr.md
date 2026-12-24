## Summary

```diff
 instruct.py stop <ticket> <id>
   interrupt the build
-  docket hold <ticket> --waits-on owner          # owner saw an empty step card
+  docket hold <ticket> --reason 'Stopped on the owner's instruction <id>;
+                                 to continue, say "resume <ticket>" in chat'   # re-scope hold, no card
 instruct.py outcome <ticket> <resume id> done
+  if no stop still binds and the hold is that stop's re-scope hold → docket release <ticket>
 go-state.py
+  a re-scope hold matching an unresumed stop is accounted for, not stale or stalled
```

Tickets: sk-y87 (lesson)

On 2026-12-17 15:49 UTC the owner got a step card for sk-3k1's stop with nothing to do on it, and marked it done.

## Evidence

- **Before:** CLI test found `waits_on: owner` and no resume line; both go-state board paths reported a 90-minute stop hold as stale.
  **After:** submission stays blocked through the resume's acting; the resume's done releases the matching hold; a hold for a different stop survives; both board paths treat an unresumed stop's hold as accounted.
- `python3 scripts/check.py`: 0 errors. Dispatch unit tests: 463 OK.

## Merge Danger

**Door:** Two-way

**Blast Radius:** Dispatch

Reverting leaves any re-scope stop holds in place; release them by hand on resume. Docket's own stalled board (and the turn-end hook that reads it) still flags a re-scope hold older than an hour; follow-ups go to the docket and dotfiles coordinators.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
