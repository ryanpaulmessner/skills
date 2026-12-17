## Summary

A coordinator can no longer leave approved work parked on another session: the wake-up check lists such holds and the skill says to act on each one.

```diff
 go-state.py (run at every wake-up)
+  "stale_holds": [{id, reason, age_minutes}]   always present, usually empty
+    a hold older than 60 minutes that waits on neither the owner nor a ticket that is still open
+    (a hold on a ticket that has since closed is listed too); a failed read is still "unknown", exit 1

 dispatch SKILL.md
+  For each stale_holds entry this turn: run the awaited command, preview or check yourself if you
+  can; check the fact directly (installed version, hc get, the pull request) and act; or file an
+  owner step or question and re-hold with --waits-on owner. Never just report waiting.
   "Dispatch never starts services" now reads "tracker services"
```

Nearby wording in the Go queue and Wake-ups paragraphs was shortened to fit (9,782 of 9,800 bytes); the report lists the rules kept.

## Evidence

- **Before:** on 2026-12-14 two approved tickets sat held on other sessions until the owner said the coordinator was stalled. Five fresh sessions given a wake-up with those two holds: 5 of 5 checked the installed version themselves, 0 of 5 would start the awaited preview, each citing the rule against starting services.
  **After:** 5 of 5 act on both in the turn. The first wording carried the preview case as its example, so it was sent back; with the example replaced by the general rule and a third hold the text does not mention (another repo's test suite on a branch), 5 of 5 act on all three.
- `go-state.py` tests failed first: an old hold with no target and a hold on a closed ticket are listed; holds on the owner, on an open ticket, and fresh holds are not; an unreadable hold list gives exit 1 with no output. In the main checkout it printed `"stale_holds":[]`.
- 158 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** no real stale hold existed to list; the non-empty cases ran against a fake docket. The sessions showed decisions and executed nothing.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator reads the new rule once main is synced. A coordinator may now start another repo's preview or run its checks to clear a hold, where before it waited.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
