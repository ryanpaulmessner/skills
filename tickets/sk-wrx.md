---
id: sk-wrx
title: "coordinator-start --headless --json for far machines (docket-4bo.13)"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 77 at head ad147df: coordinator-start --headless --json [--fresh | --resume-from ADDRESS] REPO|--global, no herdr-app calls, one JSON line on success. 201 tests; one real start and reuse in a throwaway checkout. Far-transport trial is docket-4bo.13's."
---

Source: docket coordinator t1fx, 2026-12-14, from the docket-4bo.13 build (far coordinators). The docket window calls the launcher on a far machine over its existing transport.

Contract requested:
  coordinator-start --headless --json [--fresh | --resume-from <ended address>] REPO
  coordinator-start --headless --json [--fresh | --resume-from <ended address>] --global
- No herdr-app calls at all, even on reuse (no focus, no space creation in the app); a persistent labelled hc terminal (role=coordinator or role=global-coordinator, session label as today).
- Default: start, or reuse a live one.
- --resume-from requires that ended address to be the hung-up coordinator for this checkout and never silently starts fresh; mismatch or not resumable is an error.
- Exit 0 with stdout exactly {"address":"t8"} for a live, verified new or reused terminal; nonzero with a message on stderr on failure; nothing else on stdout.
- Path the window calls: ~/.claude/skills/dispatch/scripts/coordinator-start (the dispatch skill link; no machine-specific path).

Build: extend skills/dispatch/scripts/coordinator-start and test_coordinator_start.py; existing interactive forms unchanged. README 'Find a build' gets one line. Acceptance: tests for start, reuse, --fresh, --resume-from match and mismatch, --global, failure output; one real headless start and reuse on this machine in a scratch checkout, verified with hc get.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
