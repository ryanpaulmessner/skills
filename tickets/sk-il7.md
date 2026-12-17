---
id: sk-il7
title: "Design round retire accepts a prototype based on an unmerged branch that origin has"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 94 at head ab2a026: design-round retire accepts a base on an unmerged origin branch; refuses unprotected commits and a failed fetch. 228 tests with real git. The real retire of docket-u7y and docket-2nt is to be reported by t1fx (tracked on sk-2ig)."
---

## For you
A design round whose mockups were built on top of an unmerged branch (so they show the look that is about to ship) can be retired with the tool. Today it is refused, and no flag gets past the refusal.

## Why now
First real design round, 2026-12-14, docket-u7y (docket coordinator t1fx): 16 images pinned on pr-assets and the design question filed, then 'closeout.py retire docket-u7y --design-round' refused with 'unsafe design round base'. The throwaway branch was based on origin/fix/docket-jei-colours-back plus a local merge of another unmerged fix, not on the default branch. The worktree, branch and terminal are left in place until this is fixed. Found during the end-to-end proof sk-2ig.

## Touches
- skills/dispatch/scripts/closeout.py check_retire, design-round branch (the two merge-base checks near 'unsafe design round base'): today the recorded base must be an ancestor of both the prototype tip and the main checkout's HEAD, and the check runs before --discard-design-branch is considered
- Decide and state the rule. Proposal: the recorded base must be an ancestor of the prototype tip (unchanged) and reachable from the default branch OR from some branch on origin, so deleting the local prototype branch can only lose commits made in the round. Commits between the base and the tip that are merges of other origin branches lose nothing; say what happens to a local-only merge parent (refuse and name the commit, unless --discard-design-branch).
- launch.md Design round bullet: 'prepare a fresh throwaway branch from main' becomes 'from main, or from an origin branch when the mockups must show unmerged work; say which in the brief'
- tests in test_closeout.py

## Leaves alone
The rule that a design round never publishes. The image proof check. Ordinary retire.

## How to check
- Tests, failing first: a round based on an origin branch that is not merged retires; a round whose base exists nowhere on origin is refused, and is allowed only with --discard-design-branch; a prototype containing a commit reachable from no origin ref other than through the prototype is named in the refusal.
- Then the real one: t1fx reruns 'closeout.py retire docket-u7y --design-round' and reports the result.

## Risk or cost
Loosening the base check could let retire delete a branch holding real unmerged work that exists nowhere else; the reachable-from-origin rule is what prevents that and must be tested with real git, not fakes.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: t1fx's facts for the real case, 2026-12-14: worktree made with 'git worktree add -b design/docket-u7y-round ../docket-designround origin/fix/docket-jei-colours-back' then prepared, so the recorded base is ac36971, an origin branch tip that is not an ancestor of the main checkout's HEAD. The build then merged origin's fix/docket-bvh-viewer-switch-back (local merge commit 1181540, both parents on origin, disposable). Nothing in the round's commits needs keeping; PNGs are pinned on pr-assets. Acceptance for the fix: this exact shape retires without --discard-design-branch (a merge whose parents are all reachable from origin loses nothing).
