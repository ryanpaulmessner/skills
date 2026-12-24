---
id: sk-xr6.84
title: "Passing gates drop their timing lines, so gate time is visible only on failure"
type: chore
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-23
close_reason: "Merged in PR 341 at e6e2363; regated and approved at 4ba5143"
stage: "end"
---

## For you

Passing gates keep their timing lines, so docket can show where gate time goes instead of only seeing it when a gate fails.

**What happened**

From docket-nwi.51 (gate time), raised by the docket coordinator (t5cg) on 2026-12-22: docket's gate prints `gate: <step> Ns` per step and `gate: total Ns (including slot wait)`. `closeout.py` captures a gate's output and keeps it only on failure (in `gate-fail-N.log`), so passing runs lose the timing. nwi.51 cut docket's gate from 653 s to 512 s after admission; seeing per-step time on passing runs is how the next cut gets found.

**Wanted**

- When a gate passes, `closeout.py gate`, `publish` and `regate` keep the lines matching `^gate: ` from its captured output in the gate record (`gates.json`, per gate command), in order. Other output is still dropped on a pass.
- Failure logs are unchanged.
- Say in `closeout.md` where the lines are kept, so docket can read them.

## How to check

- CLI test: a passing gate command that prints `gate: build 12s` and `gate: total 30s (including slot wait)` among other lines leaves exactly those two lines in `gates.json` for that command; a failing one still writes its full log.
- `python3 scripts/check.py` passes, and `verify-merge-approval` if the gate record's shape changes.

## Visual change

No
