---
id: sk-73e
title: "A coordinator self build looks stalled to docket and the stop hook"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-h4j
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-17
close_reason: "Skills half merged (PR #168: go --self claims unclaimed tickets) and docket half merged (docket-ewl, docket PR 341). Live check: launch.py go sk-73e --self claimed it (in_progress); docket stalled accounts it building on coordinator t2j7, no hold, not listed unclaimed."
kind: break_fix
---

## For you
When the coordinator builds a ticket itself (`launch.py go --self`), docket and the stalled-Go stop hook see it as being built, not as stalled or unclaimed.

## Why now
2026-12-17, sk-h4j. `launch.py go sk-h4j --self --design none` made the worktree but left the ticket `open`. The stop hook then blocked with 'Stalled Go tickets: sk-h4j'. Claiming it by hand (`docket update --status in_progress`) gave `stale_claim: true` because no terminal carries `ticket=sk-h4j`. Only a hold made pickup show `building`, and `docket hold` without `--waits-on` recorded `waits_on: rescope`, which was wrong.

## Touches
`skills/dispatch/scripts/launch.py` (the `--self` path: claim the ticket, and give the claim an owner docket can see, such as the coordinator terminal's ticket label or a recorded self-build marker). `~/.claude/hooks/stalled-go.py` and docket's `stale_claim` rule may need to accept that marker. Check with docket's coordinator before changing docket.

## Leaves alone
Pi builds.

## How to check
`launch.py go <ticket> --self` in a scratch repo: `docket ready --go --json` shows `building` without a hold, `stale_claim` is false, and the stop hook stays quiet until publish.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
