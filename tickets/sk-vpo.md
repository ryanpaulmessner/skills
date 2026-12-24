---
id: sk-vpo
title: "launch.py round ignores a design pick recorded with launch.py design"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 231: round renders the loop's recorded design pick; findings with a different pick are refused before anything is written."
stage: "end"
---

## For you
After you pick a new design for a build, its next fix round starts without the coordinator hand-editing a brief.

## Why now
Reported by docket's coordinator on docket-u0h. `launch.py design <ticket> --design LINE` updates the Design line in loop.md (record_design / replace_design). But `launch.py round` takes the ## Design section from the latest brief-rN.md (brief_design), which still holds the old pick. The round then refuses with "wrong Design question/proposal/option". The workaround was a hand edit of brief-r3.md.

## Touches
- skills/dispatch/scripts/launch.py: make `design` and `round` agree on one source for the current pick. Either `design` also rewrites the latest brief's ## Design section, or `round` reads the loop's Design line. Prefer whichever keeps one source of truth.
- A test: launch, record a new pick with `design`, then `round` succeeds and the new brief carries the new pick.
- launch.md, if it says where the pick lives.

## Leaves alone
How the first brief takes its ## Design section, and docket's design questions.

## How to check
The new test fails before the change and passes after. The dispatch suites pass on both Pythons, and `python3 .claude/skills/verify-factory-stage-log/check.py` still reports no rule breaks if stage logging is touched.

## Risk or cost
Low. Only marked (design) builds that get a new pick between rounds.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
