---
id: sk-zss.1
title: "Factory merge-types table and protected paths; stage log records the head"
type: task
status: closed
priority: 1
parent: sk-zss
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 240: factory merge-types table and protected paths, checked by check_factory; stage log records head on build->review and review->publish."
stage: "end"
---

## For you
The shared factory defines the merge types (production, personal, prototyping) and the always-protected paths in one table, and every stage-log move records the pull request head it was made at, so docket can tell whether the gate and review passed at the current head.

## Why now
First ticket of the approved merge-types spec (sk-zss; docs/specs/merge-types.md, decisions 1-4, 6, 9, 10; pack docs/specs/merge-types.design.md, Data).

## Touches
factory/factory.yaml (an x-house merge-types table: per type owner_approve, review, gate; plus the default protected paths agents/claude-hooks/, pi/house-guard/, factory/, .factory/), the factory check (validates the table, and that factory/ itself is listed as protected), and the loop record's stage log (a head SHA on build→review and review→publish moves).

## Leaves alone
docket's verdict (docket ticket for sk-zss decision 8); guards; dispatch's review skip.

## How to check
The factory check passes with the table, and fails when a type lacks a field or factory/ is missing from the protected paths. A build's loop record shows the head SHA on its review and publish moves; older records without it still parse. Tests cover both.

Interfaces: produces the merge-types table (name → owner_approve, review, gate) and the stage-log `head` field, consumed by the docket verdict ticket.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-19 user: Report reviewed. Publish waits for sk-uzq (main's dispatch suite is red) so its base merge is gated on green code.
- 2026-12-19 user: [instruction 3a512ee9771f] Owner-chat: the owner sees three stalls, which are the finished builds sk-vk9 (t30f), sk-zss.1 (t30m) and sk-a8h (t30r); go-state lists all three as turn_ended. Their publishes waited on the main sync and sk-uzq. That is done now: #238 merged at 7743fb0, local main matches origin, and sk-vaj and sk-uzq are closed. Please review and publish all three now, or say what still blocks each. sk-vk9 report notes: it ran on Haiku although its notes asked for Opus, so the slot paths may need a closer review; and it did not check the nwi.13 JSON against live docket.
- 2026-12-19 user: [instruction 3a512ee9771f acting] Reviewed all three reports; republishing sk-vk9, then sk-zss.1, then sk-a8h one after another (closeout.py publish, background) now that main is green at 7743fb0. sk-vk9's slot code was read by the coordinator (Haiku build); nwi.13 shapes unverified live, stated in its PR.
- 2026-12-19 user: [instruction 3a512ee9771f done] sk-vk9 merged in PR 239 and sk-zss.1 in PR 240, both retired; sk-a8h republishing after resolving two doc conflicts with main.
