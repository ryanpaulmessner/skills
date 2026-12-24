## Summary

A coordinator self build left its ticket `open`, so the stalled-Go stop hook blocked the coordinator for a ticket it was working on (sk-h4j, 2026-12-17). `launch.py go --self` now claims its tickets the way `start` does for a build.

```diff
 main: go
   prepare(args)
+  if --self:
+    for each ticket unclaimed in `docket ready --go`
+      docket update <ticket> --status in_progress
   if not --self: fill, start   # start already claims
```

`prepare --self` alone still claims nothing. A ticket that is already claimed is left alone.

docket still reads a terminal-less claim as `stale_claim`. That half belongs to docket's docket-ewl: a ticket whose loop says `Author: coordinator` and has a live `Coordinator:` terminal counts as building. Until it lands, `launch.md` says to hold a self build with its reason until publish.

Tickets: sk-73e

## Evidence

- **Before:** `launch.py go sk-h4j --self --design none` left sk-h4j `open`. The stop hook answered `Stalled Go tickets: sk-h4j`.
- **After:** `test_go_self_claims_unclaimed_tickets` claims `demo-1` with `docket update demo-1 --status in_progress` and starts no terminal. `test_go_self_leaves_a_claimed_ticket_alone` and `test_prepare_self_does_not_claim` make no update. All 9 self tests pass, and so do the full suite and the Python 3.9 suite (gates).

Nothing to try by hand beyond the next `go --self`.

## Merge Danger

**Door:** two-way

**Blast Radius:** small. Only `go --self` changes, by one docket status update.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
