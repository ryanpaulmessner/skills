---
id: sk-nda.17
title: "coordinator-start --focus --expect ADDRESS REPO: focus exactly that coordinator, never start one"
type: task
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 55. Real checks from the branch and again from the installed launcher after sync: made-up address exits 1 with one line; another repo coordinator refused; own address prints \"skills: focused t75\"; coordinator terminal list unchanged. Docket coordinator told."
---

## Incident
2026-12-14, request from the docket coordinator (t1) for docket-dnc.37.20, which adds a clickable coordinator control to the docket window. Docket needs a focus-only call that can never start a session. Today '--focus' returns 0 with 'herdr-app unavailable' on stderr, and starts a new coordinator when none is found.

## Build
Contract docket will use: 'coordinator-start --focus --expect ADDRESS REPO'
- brings exactly that terminal to the front; never starts anything
- stdout on success: '<repo>: focused ADDRESS'
- exits non-zero with one stderr line when: the terminal is gone; ADDRESS is not the coordinator for REPO (role=coordinator, cwd = REPO's main checkout); the Herdr app cannot be reached or the focus call fails
- --expect without --focus is a usage error
Unchanged: 'coordinator-start [--focus] REPO' (start or reuse).

## Acceptance
- [ ] Tests with fake hc and herdr-app, failing first: success line; gone; wrong repo; not a coordinator; app unreachable; no 'hc run' in any --expect case; plain start and --focus behave as before
- [ ] Real check: --expect with this coordinator's own address focuses it; with a made-up address exits non-zero and starts nothing
- [ ] The docket coordinator is told the ticket id and when it is installed (the launcher is linked from this checkout, so installed = merged and main synced)
