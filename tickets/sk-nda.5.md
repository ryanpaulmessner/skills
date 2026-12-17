---
id: sk-nda.5
title: "dispatch: hold or build every approved ticket in the same turn"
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
close_reason: "Merged in pull request 34. Fresh sessions: old text 0/5 recorded a hold, new text 5/5 launched the buildable ticket and held the other with --waits-on owner; go-state.py no longer lists a ticket with a live build (test failed before, passes after)."
---

## Context
Asked by the docket coordinator 2026-12-13 after docket pull request 81: the owner's window now shows every approved ready ticket as building, held, waiting on you or unclaimed, and flags a repo that has an unclaimed one. skills was flagged: four approved tickets were waiting for good reasons recorded only in notes and stages.

## Rule to add (dispatch 'Go queue' / 'Wake-ups', and orient's Frontier report)
On every ready line and every wake-up, each ticket in 'docket ready --go --json' leaves the turn either building (a live terminal labelled ticket=<id>) or held: 'docket hold <id> --reason "<plain words>" [--waits-on owner|<ticket-id>]'.
- --waits-on owner: a step only the owner can do; the reason is written as the instruction to him.
- --waits-on <ticket-id>: a ticket in any configured repo; the hold expires when it closes. The target must be open: if it is already closed, the wait is over, so build.
- No --waits-on: the ticket needs re-scoping.
- 'docket release <id>' undoes a hold. A hold never touches the go mark and needs no owner flag. 'pickup' in ready --go --json shows the result per ticket.
- One build carrying two tickets: label the terminal with the primary and hold the other with --waits-on <primary>.
- Replace the coordinator's use of 'docket stage' as a wait marker with holds.

## Acceptance
- [ ] dispatch and orient state the rule; go-state.py or the wake-up table does not contradict it
- [ ] Fresh-session check (writing-for-agents method): given a ready line with one buildable and one blocked-on-owner ticket, 5 of 5 sessions launch one and hold the other in the same turn; control with the current text shows the gap
- [ ] python3 scripts/check.py and the dispatch script tests pass
