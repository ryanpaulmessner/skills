---
id: sk-wf3
title: "to-tickets and design-pack say every pictured option needs its own image files"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "No change needed. Scratch-repo evidence (builds/sk-wf3/report.md): the installed docket accepts one Before image shared across options when it is given once per change, which is what to-tickets already says; it refuses only a Before given twice for the same change ('file before once per change'). The 2026-12-14 refusal belonged to the old list form."
---

## For you
An agent filing a design question no longer has it refused for reusing one Before image across options.

## Why now
Carried from the design proof sk-2ig (closed 2026-12-15). 2026-12-14: 'docket question new --kind design' refused a proposal that reused one Before image URL in two options: 'expected unique immutable design images in evidence order'. Neither skills/to-tickets nor skills/design-pack says each option needs its own files. Since then docket-u7y added named before/after sides; first check with the docket coordinator (t1fx) whether docket still refuses a shared Before image in that form. If it no longer does, close this with that evidence.

## Touches
- skills/to-tickets/SKILL.md or its design reference, and skills/design-pack if it names image files: one line, where the pictured options are described

## Leaves alone
closeout.py and launch.py checks.

## How to check
With writing-for-agents: baseline five fresh sessions asked to list the image files for a two-option design question that shares one Before screen; five after. If the baseline does not fail, change nothing and say so.

## Risk or cost
One more always-read line; keep to-tickets within its size.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
