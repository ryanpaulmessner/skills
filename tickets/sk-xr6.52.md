---
id: sk-xr6.52
title: "Runner row 11 launches the real build in three steps and loses the design round's runner records"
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
close_reason: "Merged in PR 299 at 1bc34f3: launch.py prepare keeps Runner lines and prepare --from takes the after_pick slot before writing; seven gates passed at the published head."
stage: "end"
---

## For you
When the factory runner starts the real build after you pick a design, it gets the slot that pick is owed, and the record of the design round's workers is kept.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.10 build. Runner row 11 runs prepare, fill and start as separate steps. launch.py asks for the ranked after_pick slot only under go --from, so the three-step path never asks for it. And a successful prepare rewrites the earlier Runner lines in loop.md, losing the design round's agent records.

## Touches
skills/dispatch/scripts/launch.py: prepare keeps existing Runner lines in loop.md when it replaces the build fields, as it already keeps the stage log. Either row 11 in factory/factory.yaml and docs/specs/factory-runner.md calls go --from as one effect, or start asks for the after_pick slot when the ticket has an answered design round; pick one and justify it. Tests. Take the details from builds/fm-0v5.10/report.md in the foreman checkout once that build reports; the brief must quote it.

## Leaves alone
How a coordinator launches by hand with go. Docket's slot ranking.

## How to check
A CLI test with fake docket: after a design round with Runner lines in loop.md, the real build's preparation leaves those lines in place. A second test: the row 11 path, exactly as the table gives it, asks docket for the after_pick slot. check_factory passes.

## Risk or cost
Small to medium: prepare is on every launch path. Blocked on foreman's fm-0v5.10 report.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: hold released; foreman's report is in (~/dev/utils/foreman/builds/fm-0v5.10/report.md, 'Blocking contract gaps'). The brief quotes its item.
