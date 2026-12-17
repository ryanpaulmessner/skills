---
id: sk-nda.10
title: "Skills say owner-only actions are docket steps (docket step create --then), and what ends a hold"
type: task
status: closed
priority: 2
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 52. Fresh sessions on the real files: 0/5 to 5/5 creating a step, 0/5 to 5/5 reading and verifying before resuming; steps/ managed by sync-main and records (tests failed first); the refused tickets-skill edit landed with a normal pi edit after pull request 50."
---

## Incident
2026-12-14: the docket coordinator (t1) reports that docket now has steps for things only the owner can do ('docket step create --then', with --evidence and a result arriving in docket-dnc.37.18), and that after docket-lpu a hold ends only by release, an owner step's outcome, or a settled closure. The skills still tell a coordinator to use 'docket hold --waits-on owner' or a confirm question whose ask is the instruction. The owner's step for sk-d3m arrived here as '[docket step <id>] done', a wake-up line the dispatch Wake-ups table does not list.

## Build
- tickets and dispatch (Owner asks, Wake-ups): owner-only action = a step; decision = a question; pull request = neither. Add the '[docket step <id>] done' line and what to verify before acting on it.
- Read 'docket step --help' on the installed docket first; do not describe flags that are not merged.

## Acceptance
- [ ] Fresh sessions before and after, 5 each: asked to get the owner to run a command, the session creates a step, not a hold or question
- [ ] check.py passes; dispatch SKILL.md stays under 9,800 bytes

## Notes
Waits on docket: the lpu fix and docket-dnc.37.18 merged and installed.
- 2026-12-13 user: Also in scope (seen 2026-12-14): docket now writes a steps/ folder in the main checkout. sync-main.py and closeout.py records manage only tickets/, questions/ and builds/, so step records are neither published nor reconciled. Add steps/ to the managed folders, with tests.
- 2026-12-13 user: Build reported partial: scripts and dispatch text committed on the branch; the tickets skill change is builds/sk-nda.10/tickets-skill.patch, refused by the guard's file check (refused line reproduced: the new description naming 'docket questions, steps'; also any text with --owner). Lands per the owner's answer to sk-q-4c5dc3fd3d09e202.
- 2026-12-13 user: Owner chose (sk-q-4c5dc3fd3d09e202): wait for the guard fix in dotfiles (dot-qgq) before the tickets skill edit lands. Build t170 is parked with its patch; resume it when dot-qgq is merged and installed.
- 2026-12-13 user: Root cause corrected (dot-qgq report): 'tickets/' in the path plus the word 'go' in the edit text, not the owner flag. The skills-side half of the fix is sk-nda.12; this ticket's build resumes after it.
