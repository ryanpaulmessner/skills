---
id: sk-xr6.67
title: "retire --abandon removes a build whose pull request closed unmerged"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-22
close_reason: "Merged in PR 314: abandon of a closed PR retires cleanly"
stage: "end"
---

## For you

When you drop a build whose pull request was closed without merging, `closeout.py retire --abandon` cleans it up: it removes the worktree and the local branch once it has checked the branch tip is on origin. Today it refuses with `need a MERGED pull request for <branch> into main`, and the coordinator has to remove the worktree by hand and leave the branch behind.

**What happened**

2026-12-21, reported by the docket coordinator (t5cg). docket-xg4.37.2: pull request 479 was closed unmerged as superseded, and the owner accepted dropping it (docket-q-f6807d7bcbbc554e). With docket's stage at `end`, `retire --abandon` still refused. The coordinator removed the clean worktree and closed the ticket by hand; the local branch `feat/docket-xg4.37.2-stalled-chip` remains, because the shell guard refuses force-deleting a branch (its tip 9243620b is on origin).

**Why it fails**

`check_retire` in `skills/dispatch/scripts/closeout.py` only skips `merged_pull()` for a design round or an unchanged branch (`a.unchanged`). An abandoned build with commits falls through to `merged_pull()`, which requires `state == 'MERGED'`. `--abandon` already requires docket at `end` and a logged `end`, so that check is not what protects the work.

**Wanted**

- With `--abandon` and a branch that has commits, accept a pull request for that branch in state `CLOSED` (not merged), or no pull request at all, instead of requiring `MERGED`.
- Before removing anything, require the local branch tip to be on origin (`git branch -r --contains <tip>` or the same check retire uses for base merges). If it is not, refuse and say which commits would be lost.
- Then remove the worktree (same keep rules as today) and delete the local branch with the same guarded deletion retire already uses. Do not delete the remote branch.
- Keep `--abandon` refusing while the pull request is still `OPEN`.
- Leave the merged path, design rounds and `--keep` unchanged.

Sibling: sk-6us is changing retire's keep rules in the same function; whichever lands second merges the other.

## How to check

- CLI test with a real Git repo and fake `gh`: a build with commits, its pull request `CLOSED`, tip pushed, docket at `end`. `retire --abandon` removes the worktree and the local branch, and the remote branch stays.
- Same, with one local commit not on origin: retire refuses, names the commit, and removes nothing.
- Same, with the pull request `OPEN`: retire refuses.
- The existing retire and abandon tests pass unchanged, and the seven dispatch gates pass.

## Visual change

No
