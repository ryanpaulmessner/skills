---
id: sk-xr6.46
title: "Runner abandon row cannot call retire --keep, and a hold cannot name its recovery agent"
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
close_reason: "Merged in PR 293 at b1495e3: closeout.py retire --keep REASON --abandon and loop_record.py event hold-recovery; row 34 names the command; seven gates passed at the published head."
stage: "end"
---

## For you
When the factory runner abandons a build, its retire step works as the runner table says, and the hold it leaves names the recovery agent working on it.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.9 build (the runner's abandon row, effect retire_keep). closeout.py retire --keep refuses without exactly one of --step, --question or --waits-on, and the row supplies none. Also loop_record.py hold events are append-only, so the recovery agent's address cannot be attached to the hold after launch.

## Touches
Either the runner row in factory/factory.yaml and docs/specs/factory-runner.md (name which form of --keep the abandon row passes and where its value comes from), or closeout.py retire (a form of --keep the runner can call). Pick one and justify it. skills/dispatch/scripts/loop_record.py: a way to record the recovery agent's address against an existing hold, as a new appended event, not an edit. Tests. Take the exact contract from builds/fm-0v5.9/report.md in the foreman checkout once that build reports; the brief must quote it.

## Leaves alone
What --step, --question and --waits-on do for a coordinator today. Docket's hold rules.

## How to check
A CLI test: the abandon row's retire call, exactly as the table gives it, succeeds on a kept build. A second test: after a hold event, the recovery agent's address is recorded and read back with that hold. check_factory and the stage-log check pass.

## Risk or cost
Small to medium: retire is shared by every repo. Blocked on the contract in foreman's fm-0v5.9 report.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: hold released; foreman's report is in (~/dev/utils/foreman/builds/fm-0v5.9/report.md, 'Unavailable effects, guards and remaining work', items 'row 34 retire_keep' and 'owner facts and attachment'). Requested: an explicit no-ask abandon form of retire --keep that accepts an already recorded end, skips owner-ask creation and a second end write, and keeps the existing safety checks; and a linked operation that attaches the recovery agent's address to a hold after launch.
