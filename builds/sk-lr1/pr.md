## Summary

A project the owner has parked stays quiet. This is the skills half of docket-mko, which is built but not installed; nothing changes until docket reports a parked project.

```diff
 global coordinator (global.md), per notice, by `source` in `docket coordinator --json`
+  parked → skip silently: forward nothing, merge nothing even if approved,
+           no message to the owner, start no coordinator
   own / repo_config → pass the notice on
   unreachable / conflict / ambiguous → tell the owner once
   covered → tell the owner once; merge only a verified approved pull request

 repo coordinator
+  capacity status "parked" → no launch, no hold, no message
+  launch.py start → "<ticket>: this project is parked; only the owner brings it back"

 orient
+  reads `docket coordinator --json`; parked projects appear on one
+  "Parked" line and nowhere else (not Needs you, not failures, not Frontier)
```

Agents never park or bring back a project, and never ask for one to be brought back.

## Try it

Nothing to try until docket-mko is installed. After that: park a project in docket, then run `/orient` in any coordinator. The project should appear only on a "Parked" line, and the global coordinator should stay silent about its notices.

## Evidence

- **Before:** fresh global-coordinator sessions given a ready notice and an approved pull request for a parked project: 0 of 5 stayed silent; all five would message the owner to start a coordinator.
  **After:** 5 of 5 did nothing and said nothing.
- Fresh orient sessions with one parked project holding an unclaimed Go ticket: before, 0 of 5 correct (all listed it under Needs you, Frontier and Next); after, 5 of 5 listed it only as Parked.
- New test, failing first: launch with capacity status `parked` and free slots refuses with the parked message and starts nothing. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 190 tests, OK.
- `python3 scripts/check.py` → 68 skills, 0 errors. Dispatch `SKILL.md` unchanged at 9,790 of 9,800 bytes.

**Not verified:** a live run against docket-mko, which is not installed. The shapes come from its build report.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Orient now makes one more docket read (`docket coordinator --json`). A coordinator in a parked project will stop launching approved tickets there without saying why; that is the requested behaviour, and docket's window shows the project under Parked.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
