---
id: sk-ser
title: "Retire accepts a local merge that adds nothing after publish"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 141 merged: retire accepts local merges after publish whose other parents are in the base and whose tree matches the base or the pull request merge, naming each; publish warns that later commits are not in the pull request. 396 tests pass."
---

## For you
Retiring a merged build no longer stops because the build worktree has an extra local merge commit that adds nothing. Reported by the docket coordinator on 2026-12-17: `retire docket-pp0` failed at verify_merged ("tip not merged into feat/docket-dnc.37.3-split-desk"). After publish, a local, unpushed commit cbc3aae merged the new base into the published head e0d5925; pull request 270 merged e0d5925, and cbc3aae has the same tree as the merge result. docket-lqi.5 and docket-lqi.14 are in the same state.

- `verify_merged` accepts a local tip that is not on the base when every commit after the published head is a merge whose other parents are already in the base and whose tree equals the base tip's tree, or the tree of a merge of the published head into the base. It names the commits it accepted. Anything else is refused as today.
- `publish` prints one line after a successful push: commits made in the build worktree after this point are not part of the pull request.

## How to check
In a scratch repository: publish, merge the pull request, then make a local merge of the new base into the build branch; retire succeeds and names the commit. Make a local commit that changes a file instead; retire refuses as today.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
- 2026-12-16 user: From the docket coordinator (2026-12-17), the hand recovery that worked for docket-pp0: confirm the extra commit adds nothing, 'git -C <worktree> checkout --detach', 'git -C <worktree> branch -f <branch> <published head>', then 'git -C <worktree> checkout <branch>' (retire refuses a detached worktree with 'wrong worktree or branch'), then retire. Until sk-ser lands, closeout.md should give these four steps if a retire stops this way.
