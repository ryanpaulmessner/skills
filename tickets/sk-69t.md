---
id: sk-69t
title: "launch.py round refuses cleanly instead of leaving a half-recorded round"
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
close_reason: "Merged in PR 196: a refused launch.py round restores loop.md byte-for-byte and removes the new brief, so the retry works; no rollback after the send or launch begins."
kind: break_fix
---

## For you
`launch.py round` either sends the round, or it leaves the loop exactly as it was. A refusal never leaves a half-recorded round that the retry then refuses.

## Why now
On 2026-12-18, `launch.py round sk-xr6.3 --from <findings>` wrote `brief-r2.md` and updated the loop (`Fix rounds: 1`, the new Brief and Report, `Round HEAD`, `Previous terminal: t2vc`). Then `check_round_pickup` refused it with `inspect docket stalled (in_review)`, a passing docket state while another PR was publishing. Running the same command again refused with `no launched terminal; inspect loop.md`, because the round had already moved the terminal to `Previous terminal`. The coordinator recovered by hand: `loop_record.py update --terminal t2vc`, then `hc send` of the brief line.

## Touches
- `launch.py` round: run the pickup check (`check_round_pickup`) before writing the brief or any loop field. Or roll the loop back on refusal. Pick one and say why.
- A test: a refused round leaves `loop.md` byte-identical and no `brief-rN.md`, and the retry succeeds.

## Leaves alone
Round content, fix-round counting, the stuck-review switch.

## How to check
Tests: with a fake docket that reports `in_review` for one call and then `turn_ended`, round refuses once, leaving the loop and brief unchanged, then sends on the retry.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
