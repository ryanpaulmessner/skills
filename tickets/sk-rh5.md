---
id: sk-rh5
title: "Build brief: stop only your own processes by PID, never pkill -f or killall"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 215"
stage: "end"
---

## For you
A build never stops another session's process by matching a pattern.

## Why now
sk-i4k.2 (2026-12-19) restarted its own gate run with a broad 'pkill -f'. The pattern matched its own shell (exit 143), and a coordinator gate run (closeout.py gate sk-sij) was running at the same time. That run survived by luck. The brief template covers terminals ('never interrupt or kill a terminal you did not start') but not processes.

## Touches
skills/dispatch/brief-template.md: one line saying to stop only processes you started, by the PID you recorded when starting them, and never with 'pkill -f', 'killall' or a name pattern. Optionally refuse 'pkill -f'/'killall' in the pi house-guard (check-file.py or ask dotfiles about block-dangerous-shell.sh); say which and why.

## Leaves alone
hc kill for your own terminals.

## How to check
The template line is present and the dispatch tests that render the brief pass. If a guard is added, test.ts refuses 'pkill -f closeout' and allows 'kill <pid>'.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Enforcement filed in dotfiles as dot-5j1 (refuse pkill -f and killall in block-dangerous-shell.sh); Backlog for the owner's Go.
