---
id: sk-c7q
title: "Review fix round for a live build has no scripted path: launch.py round refuses while the terminal is live"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 115 merged: launch.py round/start send a fix round to a live idle build and record it; 288 tests pass on 3.9 and current Python. Not yet exercised on a real session."
---

## For you
When a coordinator review finds problems, one command sends the findings to the build that is still open and records the round, instead of the coordinator composing the message and paths by hand.

## Why now
2026-12-15, sk-rep: after the build reported, `launch.py round sk-rep` printed "launch: inspect recorded terminal: hc get t262" because the terminal was live and idle, which is the normal state after a report. The coordinator fell back to `docket doc path message/report --next`, a hand-written message file and `hc send`. The loop record still says "Fix rounds: 0" and names only report.md, so a restart would not know round 2 happened.

## Touches
skills/dispatch/scripts/launch.py (`round`, `available`) and its tests; one line in skills/dispatch/SKILL.md if the command changes. Decide in the build: `round` on a live, idle terminal sends the filled round brief to that session and updates Fix rounds and the Report path in loop.md; a finished terminal keeps today behaviour (new session).

## Leaves alone
prepare, start for first rounds, close-out, design rounds.

## How to check
A test with a fake hc: live idle terminal, `round` then `fill` then `start` sends one message naming the round brief, and loop.md shows Fix rounds: 1 and the r2 report path. A working (not idle) terminal still refuses.

## Risk or cost
Small. A wrong send goes to a build the coordinator already owns.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-16 user: Live check 2026-12-16: launch.py round, fill, start sent round 2 to the live build t26f for sk-4wr.2; loop.md shows Fix rounds: 1, report-r2.md and Startup working turn=1. The round brief needs a "## This round" section in the fill file.
