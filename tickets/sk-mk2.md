---
id: sk-mk2
title: "hc-contract.py's wait check fails intermittently"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #270: hc-contract.py's wait check no longer ends on a message to its caller; 50/50 live runs pass."
stage: "end"
---

## For you
hc-contract.py passes or fails the same way on every run, so once dotfiles' doctor runs it (dot-92g), a failure means a real hc contract break.

## Why now
2026-12-19, dotfiles coordinator: a hand run of hc-contract.py failed with 'hc wait: expected a timeout on the live terminal', and the next run passed (hc 0.1.23). The check sends a line, then expects 'hc wait --timeout 1' to time out. But the shell's reply to that send can end the wait first (output, or a status change), depending on timing. The failure message doesn't show the reply that hc actually gave.

## Touches
skills/dispatch/scripts/hc-contract.py check(): print the actual wait reply on failure, and make the wait deterministic: for example, wait before the send, or wait until the reply line appears and then assert a timeout on a quiet terminal. Probe hc 0.1.23's wait reasons first. Its test, if one exists.

## Leaves alone
dotfiles' doctor wiring (dot-92g).

## How to check
50 consecutive runs of hc-contract.py pass. A deliberately broken wait (the check pointed at a finished terminal) still fails, naming the reply.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
