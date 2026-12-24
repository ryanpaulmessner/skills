---
id: sk-6us
title: "Worktrees live in a <repo>-worktrees folder and are cleaned up automatically"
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
closed: 2026-12-22
close_reason: "Merged in PR 319: build worktrees live in <repo>-worktrees, with a dry-run sweep of old worktrees"
stage: "end"
---

## For you
Build worktrees stop piling up as siblings of the repos. Each repo's worktrees live in one folder beside it, named after the repo (for example ~/dev/utils/docket-worktrees/<build name>, ~/dev/dotfiles-worktrees/<build name>), and a worktree is removed automatically once its work is merged and nothing is running in it. ~/dev/utils, ~/dev and ~/dev/music go back to holding only real projects.

## Why now
Owner, 2026-12-19: "in general, worktrees should be nested under a sibling folder to the project, the way we have it now they're just all siblings and we get a ton of sibling folders; also we should automatically clean these up". Today launch.py puts each worktree at the checkout's parent plus the build name. docket has 85 worktrees, dotfiles 24, form-engine 15 and skills 7: close-out's retire step only runs on the happy path, so --self builds, abandoned and parked builds and prototypes stay forever.

## Touches
launch.py's worktree target (and every place that assumes a sibling path: resume, restart, brief, agy hooks, Herdr space folders); closeout.py retire; a sweep that removes worktrees whose branch is merged into the work or default branch (or whose ticket is closed out of scope), whose tree is clean, and where no Herdr terminal runs, run by close-out and at coordinator start; a one-time move of today's worktrees (git worktree move for idle ones, removal for merged ones).

## Leaves alone
The main checkouts; branches (removing a worktree never deletes an unmerged branch); worktrees with uncommitted changes or a live terminal, which the sweep reports instead of touching; work_mac.

## How to check
Launch a build: its worktree is under <repo>-worktrees/, its Herdr space still nests under the repo's space, and resume and restart find it. Merge and close it out: the worktree is gone, the branch stays if unmerged elsewhere. Run the sweep on today's machine: it lists what it removed, moved and kept (with why); afterwards ls ~/dev/utils, ~/dev and ~/dev/music show only projects and the -worktrees folders. A worktree with local edits, or a live terminal, survives with a reason. Tests cover each keep rule.

## Risk or cost
Medium: deleting a worktree with unsaved work is the failure that matters, so the keep rules come first and the first run is a dry run shown to the owner. Every repo's coordinator must be idle during the one-time move.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-21 user: 2026-12-21 coordinator t5c8: claimed by hand for the existing build t3wk (inherited, reported 2026-12-20, never reviewed). Branch conflicts with main in six files; merge round sent, review follows its report.
