---
id: sk-wd5
title: "check.py always-on budget should count what Pi renders, including outside skills"
type: task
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
close_reason: "Merged in PR 225: always-on budget measures Pi's rendered skill blocks (16,438 chars, ~4,109/4,200 tokens); limit converted at the same ratio; outside skills listed for information."
stage: "end"
---

## For you
The always-on budget in scripts/check.py says the house skill list costs 2,469 of 2,500 tokens. What Pi actually sends is about 1.67 times that, and skills from outside this repo aren't counted at all. After this change the budget measures the real cost.

## Why now
Research sk-52z.3 (builds/sk-52z.3/report.md, section 1) measured it. check.py counts `(len(name)+len(description))//4`. Pi renders every skill as a `<skill><name>…<description>…<location>…</location></skill>` block, so the house list is 16,480 characters, about 4,120 tokens. Another 7.6k characters, 31% of the list, comes from Omarchy, superwhisper, pi-subagents and the repo-local beads skill, and the budget never sees it.

## Touches
scripts/check.py (the budget calculation) and its tests. Possibly the budget number, if the owner decides to keep the real cost inside it.

## Leaves alone
Skill descriptions themselves, Pi settings, and which skills load. Those are decided on map sk-52z.

## How to check
check.py reports the rendered size, including the location line. Its figure for the current house set comes within a few percent of the 16,480 characters measured in sk-52z.3.

## Risk or cost
Measuring the real cost puts the house set over its current budget at once. The build either raises the limit with the owner's agreement or leaves the gate warning-only until descriptions are trimmed.

## Visual change
No

## Details
Found by the Pi harness map sk-52z (sk-52z.3).

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
