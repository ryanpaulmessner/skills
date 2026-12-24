---
id: sk-xr6.29
title: "Worktree sweep: which untracked or ignored files are safe to discard"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-6us"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-22
close_reason: "Merged in PR 333: worktree sweep discards an owner-approved list of leftover files (__pycache__, root .pi/, docket's target/)"
stage: "end"
---

## For you
The worktree sweep clears most old build worktrees, not just a handful. Files a build leaves behind that are known to be disposable don't keep its worktree forever.

## Why now
2026-12-20, sk-6us's dry run on this machine across skills, docket and dotfiles: 7 removals, 3 moves, 136 kept. 99 of the keeps are for 'untracked or ignored files', the rule that protects unsaved work. Many of those are probably build leftovers: Pi session folders, __pycache__, node_modules, preview data. Without a list of known-disposable paths, ~/dev/utils stays crowded.

## Touches
skills/dispatch/scripts/worktree_sweep.py: a short declared allowlist of disposable untracked or ignored paths. The dry run reports what each kept worktree holds, so the owner can choose the list. Any other untracked file still keeps the worktree.

## Leaves alone
The keep rules for tracked changes, unpushed commits and live terminals.

## How to check
A dry run lists the untracked files behind each keep, grouped by path pattern. With the agreed list, tests show a worktree holding only listed files is removed and one with any other file is kept.

## Risk or cost
Medium: this decides what counts as unsaved work. The owner picks the list from the grouped dry run before any apply.

## Visual change
No
