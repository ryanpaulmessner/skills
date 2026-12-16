## Summary

The coordinator's board check stops raising a Go ticket as a hidden mark when docket already accounts it as waiting on another approved ticket. It still raises one whose blocker is parked, missing or has no Go, now with docket's root ticket and reason.

```diff
 go-state.py, for each Go ticket that is not in the queue
+  open and docket's stalled report says accounted blocked_by  →  left out; no exit 3 for it
+  accounted stalled                                           →  listed, with root and why
   no row (today's docket), or deferred                        →  listed, as today
```

go-queue.md says the same in two lines: blocked by approved work needs no line to you and no hold; a stalled root gets the hold.

Docket's side (docket-tsq) is not installed yet, so nothing changes until it is.

## Evidence

- **Before:** with a faked `blocked_by` row the check exited 3 and listed the ticket; a stalled row came back without root or why.
  **After:** the blocked ticket is absent and the exit is not 3; the stalled one carries `root` and `why`; a deferred ticket with a conflicting `blocked_by` row is still listed.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK (rerun at publish) and 246 tests OK under Python 3.9 (build's run); `scripts/check.py` 0 errors.

**Not verified:** real docket output, until docket-tsq is installed. Field names were read from docket's source and tests.

## Merge Danger

**Door:** two-way

**Blast Radius:** board

If docket accounts a ticket as `blocked_by` wrongly, the coordinator no longer mentions it; docket's own stalled check is then the only place it shows.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
