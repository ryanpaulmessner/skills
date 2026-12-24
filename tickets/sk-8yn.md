---
id: sk-8yn
title: "house-guard test.ts went red on main when dotfiles narrowed lint-approval (dot-78e) and nobody noticed"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-19
close_reason: "Fixed in dotfiles dot-sj8 (PR 115): dotfiles ci:hooks and ci:run (when hook files are staged) run skills pi/house-guard/test.ts against the committing checkout's hooks, so a hook change that breaks it fails before merge."
---

## For you
A dotfiles hook change that breaks the skills house-guard tests is caught when it lands, not by the next build that runs the gate.

## Why now
dotfiles dot-78e (cf0a59e) limited lint-approval.py SCRIPTS to the four gate scripts. skills pi/house-guard/test.ts still expected scripts/sub/check to be blocked, so 'node pi/house-guard/test.ts' failed on skills main (9bec206) until sk-em2's build found it on 2026-12-19 and fixed test.ts.

## Touches
Pick one and say why: dotfiles' hook gate also runs 'node ~/dev/utils/skills/pi/house-guard/test.ts' when a hook changes, or the dispatch close-out gate list for dotfiles hook tickets names it. Route the dotfiles side to its coordinator.

## Leaves alone
The hook policy itself.

## How to check
A hook change in dotfiles that breaks test.ts fails a gate before it merges.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: Dotfiles side filed as dot-sj8 (ci:hooks and commit-time ci:run run skills pi/house-guard/test.ts when agents/claude-hooks change). Tell t2j8 when sk-em2 merges. Close sk-8yn when dot-sj8 merges.
