---
id: sk-jrr
title: "Design-round builds read the ticket from the main checkout and never copy it into the worktree"
type: bug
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
close_reason: "Merged in pull request 105; 261 dispatch tests pass on merged main (ae96843) and check.py is clean."
---

## For you
Retiring a design round no longer stops on a stray copy of the ticket file left in the prototype worktree.

## Why now
2026-12-15, proof sk-2ig: the docket coordinator's first real 'closeout.py retire --design-round' refused on an untracked ticket copy the design build had put in its worktree; the coordinator removed it by hand and retired.

## Touches
- skills/dispatch/brief-template.md (or the design-round lines in launch.md): one line telling a design-round build to read the ticket with 'docket show' in the main checkout and to create no ticket files in its worktree
- or closeout.py retire --design-round: name the stray file and say what to do with it; pick one and say why

## Leaves alone
The retire refusal for any other untracked file.

## How to check
With writing-for-agents: baseline five fresh sessions given a design-round brief, count how many copy the ticket; five after. If the baseline does not fail, change the refusal text instead.

## Risk or cost
Small; one more line in every design brief.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
