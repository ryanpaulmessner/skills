## Summary

Publishes can run one at a time without tickets waiting their turn showing up as stalled or as stale holds. Today the coordinator chains publishes through `hc wait` terminals and re-records a hand-made hold for each queued ticket every hour.

```diff
 closeout.py publish <ticket> --title …
+  --serial           first in a chain: hold "Publishing in Herdr terminal <t>" while it runs
+  --after <ticket>   hold "Publish queued behind <ticket>" (waits_on <ticket>),
+                     wait on that ticket's publish lock, then publish as usual
+  holds released when the PR is up, on failure and on SIGTERM; terminal labelled publish=<ticket>, no ticket label
 go-state.py
+  a queued-publish hold whose waiter is alive is "waiting", never stale;
+  one whose waiter is gone is reported in stale_holds
```

Tickets: sk-xr6.78

## Evidence

- **Load measured first** (three un-niced gate runs at once, 2773f51, after sk-xr6.72's reaping fix): baseline one-minute load 16.1, median 33.9 during the run, 40.3 after 585 s, when the build killed all three per the brief. Parallel publishes are still too heavy for the desktop, so this adds a recorded serial mode.
- **Before:** `publish --after` was rejected as an unknown option, and a 90-minute queue hold read as stale.
- **After:** CLI tests: the next publish waits for the first and starts after it succeeds or fails; a waiter killed with SIGTERM releases its hold. A 90-minute queue hold stays off `stale_holds` while its waiter holds the lock and is reported once the waiter is gone. In a scratch checkout with the installed docket and Stop hook, both tickets read `held`, docket shows no running builds, `stale_holds` is empty and the Stop hook stays quiet.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** `closeout.py publish` and `go-state.py` holds

Without `--serial` or `--after`, publish is unchanged. Start the first publish of a chain before the rest: `--after` waits only if the one ahead already holds its lock.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
