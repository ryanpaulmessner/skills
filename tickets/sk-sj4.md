---
id: sk-sj4
title: "dispatch launcher starts a build only with a live docket grant"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #249"
stage: "end"
---

## For you
Builds start only when docket has granted the slot. The coordinator no longer decides admission from free capacity.

## Why now
docket's approved build-slot spec (docket repo docs/specs/build-slots.md, epic docket-nwi), proposal S1 in builds/docket-nwi/evidence/tickets-draft.md. Relayed by the docket coordinator t2j6, 2026-12-19.

## Touches
launch.py: every start (new build, design round, fix round including one sent into a live terminal, resume, restart, model step-up, the real build after a pick, --self) checks `docket capacity --json` for a live grant that matches the ticket and job, and refuses otherwise with the reason. Finishing jobs first send docket's finishing-job ask. The 'remaining > 0' admission paths and the live-terminal exception go. Tests with a fake `docket capacity`.

## Leaves alone
Docket's ranking and grant rules.

## How to check
Script tests: a granted start succeeds; not granted, lapsed, or granted to another job each refuse with the reason; a round into a live terminal without a grant is refused. Gates: python3 scripts/check.py; both dispatch unittest runs; verify-factory-stage-log check.py.

## Risk or cost
Medium: every build start in every repo.

## Visual change
No

## Blocked by
docket-nwi.11 (grants on read) and docket-nwi.13 (count everything) in the docket repo. Start after both are merged and installed.

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Also waits for docket-nwi.11; when the hold on nwi.13 clears, check nwi.11 and that 'docket capacity --json' lists grants before launching.
- 2026-12-19 user: 2026-12-19 afternoon: the start race hit 4 more times (sk-fs1, sk-4ue, sk-ujc, sk-oc9): 'ready' arrived with a free slot and another repo's build took it within the ~1 minute launch.py go spends preparing. Workaround each time: prepare, then launch.py start on the next ready.
