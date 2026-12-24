---
id: sk-flt
title: "A harness question holds only the launches it decides"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 181: model or harness questions hold only the tickets they decide, linked with --waits-on so docket releases them on answer."
kind: break_fix
---

## For you
A question about which harness a build should use (Pi or Antigravity) holds only the launches it affects. Other approved work keeps starting.

## Why now
2026-12-18, from the owner on work_mac's owner chat (relayed by docket's coordinator t2j6; full report with work_mac/t19): approved work was not picked up while a harness question was open, and again after it was answered. The question appears to have held every launch, not just the ones it decided.

## Touches
- First reproduce from work_mac/t19's report: which question, which tickets were held, and by what (a hold on each ticket, a coordinator rule, or `go-state` treating an open question as blocking).
- Then narrow it: `skills/dispatch/SKILL.md` **Owner asks** / `go-queue.md` **Hold**, and `go-state.py` if it blocks on unrelated questions. Hold only the tickets whose launch depends on the answer. On the answer, release them (with docket-e65's wake or the recheck ticket).

## Leaves alone
docket's question model.

## How to check
With fakes: an open harness question on ticket A leaves ticket B `unclaimed` and launchable. Answering it puts A back in the queue.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
