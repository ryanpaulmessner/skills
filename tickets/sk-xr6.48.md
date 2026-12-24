---
id: sk-xr6.48
title: "Runner table has no row for an owner instruction that arrives while a build is held by an owner stop"
type: feature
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
close_reason: "Merged in PR 294 at 558c812: instruction kind resume in go-state.py output, runner row 40 (owner_resume) and row 36 effects; owner chose the behaviour in sk-q-26411cb89cf005d9; seven gates passed at the published head."
stage: "end"
---

## For you
When you stop a build and later send it another instruction, such as resume, the factory runner acts on it. Today nothing would: the instruction would stay pending.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.9 build. go-state.py lists instructions only as stop or ordinary, and the x-runner table has no row for an ordinary instruction arriving while a build is already held by an owner stop. Row 36 (owner hold) starts no recovery agent, and row 35 cannot run again from held. Foreman's build fails closed: no step, the instruction stays pending.

## Touches
docs/specs/factory-runner.md and factory/factory.yaml x-runner: one new row, or a widened guard on row 39, for an ordinary instruction received in held after an owner stop. Which behaviour is the owner's decision, asked as a docket question once foreman's fm-0v5.9 report gives the details: treat an explicit resume as the owner's release, start a recovery agent to read the instruction, or keep it pending until the hold is released by hand. skills/dispatch/scripts/go-state.py only if the runner needs resume told apart from other ordinary instructions. scripts/check_factory.py and tests.

## Leaves alone
What a stop does. The coordinator's own handling of instructions in dispatch.

## How to check
check_factory passes with the new row. A table test: held after an owner stop plus an ordinary instruction leads to the chosen state and effect, and a stop arriving in held still does nothing new.

## Risk or cost
Small once decided. Needs the owner's answer first.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: foreman's report is in: ~/dev/utils/foreman/builds/fm-0v5.9/report.md, 'Unavailable effects, guards and remaining work', item 'owner facts and attachment'. It also asks for two related typed facts, to settle in the same build: an owner abandonment fact that can drive row 34 from observations, and a question or step reference on a recovery-owner result so row 39 can tell when its hold has cleared. An instruction arriving in waiting has no transition either.
- 2026-12-21 user: 2026-12-21 coordinator t5c8, from foreman's review of fm-0v5.9: runner row 36 (owner hold) lists no effects, but decisions 22 and 25 need a hold event logged and, for a stop, instruct.py stop run. Foreman's adapter does both; the row should list them. Do this in the same build; it does not depend on the owner's answer.
- 2026-12-21 user: 2026-12-21 coordinator t5c8: owner answered sk-q-26411cb89cf005d9: resume is its own instruction type; it releases the owner's stop and the build continues. Any other instruction to a stopped build stays pending for a coordinator.
