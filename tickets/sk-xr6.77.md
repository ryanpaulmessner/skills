---
id: sk-xr6.77
title: "go-state misses a stopped build whose ticket has no Go"
type: bug
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged in PR 332: go-state raises stopped builds whose ticket has no Go"
stage: "end"
---

## For you

A build that stops and waits for its coordinator is raised at the next wake even when its ticket has no Go mark, so it can't sit idle for hours unnoticed.

**What happened**

docket-e7x.5's build (t64k) waited 16 hours on "Awaiting coordinator instruction" after a gate failure, and no wake reached the docket coordinator. Its ticket had no Go mark (`go: null`; it was started from a request on the Mac), and `go-state.py` gets `needs_attention` only from `docket stalled`, whose tickets are the Go queue (`stopped_builds`, go-state.py ~220). Reported 2026-12-22 by the docket coordinator (t5cg).

**Wanted**

- `go-state.py` also lists, under `needs_attention`, every live build terminal in the repo's scope that carries a `ticket=` label (excluding `role=issue-chat` and `scratch=1`) whose native status is `done` or `idle` (or `blocked`/`error`), and whose ticket has no report newer than its current brief in `loop.md`, whether or not the ticket has Go. Rows for tickets `docket stalled` already lists are not repeated.
- A Herdr read failure leaves the result unknown (exit 1), as for other reads, not empty.

## How to check

- Test with fake docket and hc: a live build terminal for a ticket without Go, status `done`, no report newer than its brief, appears in `needs_attention` with its terminal; with a newer report it does not; an issue chat or scratch terminal with the same label does not; a Go ticket already in `docket stalled` appears once.
- On this machine: a coordinator wake run of `go-state.py --grants` lists any idle build started outside the Go queue.

## Visual change

No
