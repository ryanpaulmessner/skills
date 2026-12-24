---
id: sk-xr6.33
title: "After a design pick, the build launches even if the design round wasn't retired"
type: bug
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR #285: retire --design-round accepts an answered design question and archives the prototype branch; go on an after_pick grant names the exact retire command, then launches from base."
stage: "end"
---

## For you
Once you pick a design, the build launches from that pick, even if the design round's prototype worktree was never cleaned up. The coordinator doesn't clear anything by hand.

## Why now
2026-12-20, docket coordinator, docket-5de: a coordinator filed the design question but didn't run 'closeout.py retire <t> --design-round' while the question was open. After the owner picked:
- retire refuses with 'missing open design question';
- 'launch.py go' for the after-pick build refuses with 'inspect existing build', because the old worktree and branch still exist.
The workaround was to remove the clean worktree by hand and rename the prototype branch to archive/*, because hooks block 'branch -D'. Six more docket rounds are in the same state.

## Touches
closeout.py retire --design-round: also accept an answered design question, under the same keep rules (live terminal, dirty tree). Keep the prototype branch as archive/<branch> rather than deleting it. launch.py go on an after_pick grant: when the existing build is a finished design round, retire it through the same path first, or name that exact command. Pick one and justify it. Update closeout.md and launch.md.

## Leaves alone
Docket's question model; prototype branches are archived, never deleted.

## How to check
CLI tests with real git: a design round that's never retired, whose question is answered, goes from pick to a running build using the documented command or commands. A dirty prototype worktree, or one with a live terminal, is refused with a reason. The prototype branch survives as archive/*.

## Risk or cost
Small to medium.

## Visual change
No
