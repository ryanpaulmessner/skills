## Summary

docket now reports a claimed ticket with nothing running, so the skills stop duplicating that and keep only what docket deliberately leaves out.

```diff
 go-state.py
-  stale_claims       # in_progress, no live terminal: asked Herdr per ticket
   go_outside_queue   # a go mark on a blocked or deferred ticket
 dispatch, "Marks the queue hides"
-  run go-state.py; reset stale_claims yourself
+  run docket ready --go --json, docket check and go-state.py
+  stale_claim: true (ready) or "claimed, nothing running" (check): verify nothing owns it, reset it yourself
 orient, Frontier
+  report docket's stale_claim and check warning; list go_outside_queue under Needs you
```

The rule from lesson sk-ol2 is unchanged: a go mark is an instruction to work the ticket, and the coordinator resets a stale claim without asking the owner.

## Evidence

- **Before:** the sk-9ro.3 incident state needed `go-state.py` to be seen (`docket ready --go` printed `[]`).
  **After:** the same state replayed in a scratch repo with the installed docket: `docket ready --go --json` lists sk-9ro.3 with `"stale_claim": true`, and `docket check` warns `sk-9ro.3: claimed, nothing running`.
- Still caught by the script: run in the main checkout it lists sk-9ro.3 (go-marked, blocked by sk-9ro.5) under `go_outside_queue`, exit 3. `docket ls --json` carries both the legacy in-file mark and the new shared-folder marks.
- `python3 -m unittest discover -s skills/dispatch/scripts`: OK. `python3 scripts/check.py`: 0 errors.

**Not verified:** no fresh-agent run of the reworded paragraph. `docket update` refuses a ticket that still has a legacy in-file go mark until the owner migrates marks, so a coordinator cannot reset such a ticket (sk-9ro.3 is the only one here).

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Text every coordinator loads. If an older docket without `stale_claim` were installed, stale claims would go unreported; the installed one has it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
