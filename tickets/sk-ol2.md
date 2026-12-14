---
id: sk-ol2
title: "Owner go mark on a stale in_progress ticket went unseen -> go-state.py lists go marks outside the queue and claims with no live build"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "Check built and merged in pull request 19 (c4a3504): go-state.py flags the replayed sk-9ro.3 incident (exit 3) and is quiet on the live repo; dispatch and orient run it. Not tested: fresh-agent runs of the wording, and epic-inherited go marks."
---

## Incident (2026-12-13)
Ryan marked sk-9ro.3 Go. It had status in_progress since 2026-10-18 with no build, so `docket ready --go` left it out and no wake-up fired. Asked whether anything was working on it, the coordinator explained why the ticket did not fit and offered a status edit for approval, without reading the ticket's go mark.

What made the wrong move look right: the go queue had been read (empty) and the handoff said to launch nothing before go marks.

## Proposal
check: repo script with test, skills/dispatch/scripts/go-state.py (run by orient and by dispatch at every wake-up or owner question about a ticket)
blocks: sk-9ro.3 with status in_progress, an owner go mark and no terminal labelled ticket=sk-9ro.3 is printed under stale_claims with go true, and exits 3
passes: an in_progress ticket whose terminal is live is listed nowhere; exit 0

Build state: built in skills/dispatch/scripts/go-state.py; dispatch and orient point to it.
Follow-up outside this repo: docket could list or flag such tickets itself (reported to the docket coordinator).
