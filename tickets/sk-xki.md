---
id: sk-xki
title: "Coordinator docs log holds and recoveries in legacy syntax a runner can't follow"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: sk-xr6.88
labels: []
created: 2026-12-23
closed: 2026-12-24
close_reason: "Merged in PR 353 at 789bf7e; approved at 98602f5"
stage: "end"
---

Dispatch's coordinator docs tell the coordinator to log holds and recoveries with `loop_record.py`'s legacy syntax. Rows written that way carry no typed fields, so a runner can't follow them. `skills/dispatch/SKILL.md` → Factory gives `loop_record.py event <ticket> --event needs-coordinator|hold|recovery --reason … --evidence …`. That path (`record_event`, legacy=True) writes holds without cause or state, and recoveries without `outcome` or `resume_at`. The positional form (`event <ticket> recovery …`) refuses a recovery without `--outcome` and `--resume-at`.

Found by Foreman's watcher on 2026-12-23: sk-xki and sk-ss0 on sk-xr6.88. On sk-xr6.88 the coordinator, following SKILL.md, logged a hold at 16:55:34Z when every model was limited, and a recovery at 17:13:11Z after the owner added credits. The recovery has no `outcome resume`, so Foreman treats the hold as never cleared. Every later move of that build reads as "state held, hold still recorded". A driven build would stop there.

## For you

Nothing to do. When a build pauses and resumes, for example over a model limit, its record says so in a form Foreman can follow. Foreman won't flag that build's later steps as disagreements.

## How to check

- `grep -rn -- '--event' skills/dispatch/*.md` finds no instruction to use the legacy form. SKILL.md and recovery.md give the positional form with the fields it requires.
- `cd skills/dispatch/scripts && python3 -m unittest test_loop_record -k event`:
  - a coordinator hold and its recovery written as the docs now say carry cause, state, outcome and resume_at;
  - the legacy `--event` form is refused for `hold` and `recovery`, naming the positional command, or is kept only for reading old logs.

## Visual change

No
