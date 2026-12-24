---
id: sk-xr6.53
title: "A fix round on a design round is refused as an invalid pick"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 303 at 92955f9: launch.py round accepts a fix round for a design round in the same terminal states as a product round; five gates passed at the published head."
stage: "end"
---

## For you
When a design round's mockups need another pass, the fix round starts. Today the launcher refuses it, so a mockup round can never be sent back.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.10 build (runner row 8, design_review findings to launch.py round). round carries the recorded 'Design round: mockups only' line into start. start calls check_approval with launching false when resuming (launch.py near line 1743), and check_approval accepts the mockups-only line only when launching is true (near line 384). The design fix round is rejected as an invalid pick. I read both sites and they match the report. Foreman's build keeps the tabled command and lets it fail closed.

## Touches
skills/dispatch/scripts/launch.py: check_approval, or its call in start, accepts the recorded mockups-only line for a round or resume of a build whose loop records a design round. A test in test_launch.py.

## Leaves alone
What a first launch accepts. The rule that a mockup round never serves as a real build's design.

## How to check
A CLI test with fake docket and hc: after a design round is launched and its terminal has finished, launch.py round with findings starts the fix round. A real build's round with a pick line is unchanged, and a real build still cannot record the mockups-only line.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: foreman's fm-0v5.10 report item 2 confirms this with a read-only probe of check_approval.
