## Summary

Closing a ticket left its Go mark behind, and `docket check` warned about it until someone ran the cleanup by hand (two tickets sat that way for two days). Close-out now does it. This is the coordinator's own change, not a build's.

```diff
 closeout.py retire <ticket> --close '<evidence>'
   docket close <ticket> …
   docket check
+  docket check --clean-closed <ticket>     # for each ticket being closed
+    on failure: print "could not clear the Go mark of <ticket>: …"
+    and carry on; the retire is not undone
 retire --keep …                            # unchanged: the mark stays
```

## Try it

Nothing to run by hand. After the next ticket is closed through close-out, `docket check` in this repo should print no "stale go mark on closed ticket" warning for it.

## Evidence

- **Before:** two new tests failed: retire made no `docket check --clean-closed` call.
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 204 tests, OK. The three new tests cover: the cleanup is called on close; a failed cleanup warns while the ticket still closes and the worktree is still removed; `--keep` makes no cleanup call.
- `python3 scripts/check.py` → 68 skills, 0 errors.
- The same docket command, run by hand earlier today for sk-8d0 and sk-9ro.5, cleared both warnings.

## Merge Danger

**Door:** two-way

**Blast Radius:** close-out

One extra docket call per closed ticket. The docket coordinator confirmed that coordinators run this command for tickets already closed in the main checkout.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
