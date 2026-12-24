---
id: sk-c5p
title: "publish succeeds for a ticket whose pull request waits on a blocker"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #279: publish skips the review hold for a ticket blocked on another."
stage: "end"
---

## For you
Publishing a build whose ticket still has an open blocker opens its pull request and finishes, instead of failing on the last step. The ticket waits for its blocker before merge, which docket already enforces.

## Why now
2026-12-19, docket coordinator: publish of docket-bzn opened docket #423, then failed at pull_request. 'docket hold docket-bzn --reason "Review the pull request" --waits-on <url>' refused with 'hold requires a ready approved ticket', because docket-bzn is blocked by dot-27g.2 (merge order). Since docket-p9m.10 a pull request can be published while its ticket is blocked.

## Touches
skills/dispatch/scripts/closeout.py (publish's pull_request step: skip the review hold when the ticket has an open blocker, and record that the pull request is the ask; or treat that exact refusal as done), its tests, one line in closeout.md.

## Leaves alone
Docket's hold rules; the merge-order check (docket's blocked verdict).

## How to check
Tests with a fake docket: publish of a blocked ticket opens the pull request, skips the hold, exits 0 and prints why; an unblocked ticket still gets the hold; any other hold refusal still fails the step.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
