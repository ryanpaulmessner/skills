---
id: sk-xr6.75
title: "tip-merge commits Git's default merge message, which commit-msg hooks reject"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged in PR 334: tip-merge commits a conventional merge subject that commit-msg hooks accept"
stage: "end"
---

## For you

`tip-merge` stops failing in repos whose commit-message hook enforces conventional commits, so a PR whose base moved gets its base merged and regated instead of being sent back to the build for nothing.

**What happened**

2026-12-22, dotfiles PR 154 (dot-1d0), base 5890ec7: `closeout.py tip-merge` merged with `git merge --no-ff --no-edit`, so the commit message was Git's default `Merge commit '<sha>' into HEAD`. dotfiles' lefthook `commit-msg` runs `cog verify`, which rejected it (`Missing commit type separator :`). `tip-merge` reported `git merge failed` and sent the build a fix round, though the merged tree passed both gates. The dotfiles build made the merge by hand. Reported by the dotfiles coordinator (t5cb).

**Wanted**

- `tip-merge` (closeout.py ~2475 and ~2525) commits its merge with the same subject `publish`'s `merge_moved_base` uses: `chore(<ticket>): merge <base> into <branch>`.
- The `queue --gate` trial merge (~2582, `git merge --no-ff --no-edit <head>`) gets an explicit conventional subject too, so the queue does not fail the same way.
- A merge that fails because a hook rejected the commit is reported as a hook refusal with the hook's output, not as a merge conflict that needs a fix round.

## How to check

- A test with a real Git fixture that installs a `commit-msg` hook rejecting messages without `type(scope): `: `tip-merge` and `queue --gate` both succeed and the merge commit's subject is `chore(<ticket>): merge <base> into <branch>`.
- The same fixture with a hook that rejects everything: `tip-merge` reports the hook's refusal and does not send a fix round.
- Since sk-zss.6 (PR 320), publish accepts a reviewed head followed by merges with exactly that subject, so a tip-merged build still publishes without a new review; a test covers that path.

## Visual change

No
