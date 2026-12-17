---
id: sk-ly4
title: "Merge the work fork (ryanpaulmessner/skills work/main) into main"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-11-22
closed: 2026-11-22
close_reason: "Merged as d57907b, now on main; check.py and script tests re-run by coordinator; links applied"
---

Local main and the work fork split at d13c973: 15 local commits, 67 on work/main (fetched as refs/remotes/work/*). One merge commit so later syncs are plain merges. Dry run shows 10 conflicts: catalog.toml and the devserve, dispatch, flow, foreman, orient, statechart and tdd skills. Pairs with foreman fm-9ax; the merged skills go live only after the merged foreman is deployed.

## Acceptance
- [ ] One merge commit of work/main; scripts/check.py passes; skill script tests pass
- [ ] Local-only skill changes survive (devserve systemd backend sk-99j, GPT tier table in dispatch, orient extras, pstack pin 4dd1d05)
- [ ] Work-only content that assumes macOS or the work repos is listed, and is harmless on this Linux host
