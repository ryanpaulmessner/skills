---
id: sk-xr6.55
title: "A reviewed build waiting for a fix-round slot still counts as unreported and blocks the stop hook"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 310 at e0bf263: go-state.py drops a report from unreported when docket shows a pending fix_round or a newer same-round review file exists; five gates passed at the published head. Stop-hook path without capacity: docket-nwi.41."
stage: "end"
---

## For you
When a coordinator has read a build's report, written its review and is waiting for a slot to send the fix round, `go-state.py` and the stalled-Go stop hook stop listing that build as unreported. Today it stays listed until a round is sent or a pull request is published, so the hook keeps blocking the coordinator's turn end for work that is already handled.

## How to check
- `go-state.py` `unreported()` lists any in-progress ticket with a current report file and no open pull request. CLI test with the suite's fakes: a ticket with a pending `fix_round` slot ask is not in `unreported`; nor is one whose `review.md` is newer than its current report.
- A build with a report and neither of those is still listed.
- `stalled-go.py` (dotfiles hook, read only here) shows the same result through go-state.
- Reported by the foreman coordinator on 2026-12-21.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: docket coordinator t5cg reports the same symptom from the hook side: under load 'docket capacity --json' takes about 10 s, so stalled-go.py's not_queued() exhausts its 13 s budget and returns the list unfiltered, blocking every stop with 'Unreported builds: docket-sux' for a reviewed build queued for its fix round. If go-state.py itself drops such a build from unreported, the hook no longer depends on that second slow read. The hook is in dotfiles (agents/claude-hooks/stalled-go.py), out of scope here.
- 2026-12-21 user: 2026-12-21 coordinator t5c8: foreman reports a second case: fm-0v5.9 and fm-0v5.10 were reviewed with a pass (review.md newer than the report) but cannot publish yet because they conflict with a sibling PR awaiting approval. No fix_round ask is pending, so only the 'review newer than the report' rule covers it. That rule must hold for a passing review too, not only for findings.
