---
id: sk-zss.2
title: "Dispatch follows project type: prototyping skips review; notice after a typed merge"
type: task
status: closed
priority: 1
parent: sk-zss
blocked_by: ["docket-bzn","dot-hfs","sk-zss.1","sk-zss.3"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #284: approved merges docket's type_personal and type_prototyping verdicts only at the affirmed head; retire posts one Inbox notice after a typed merge; production still needs Approve. Prototyping routing continues in sk-zss.4."
stage: "end"
---

## For you
Dispatch follows the project type: prototyping builds skip the review stage, and after any merge without your Approve, close-out leaves an Inbox notice ("Merged by the personal rule", link, head, how to revert). One real personal-project build merges on its own, and one production build still waits for your Approve.

## Why now
Merge-types spec (sk-zss; docs/specs/merge-types.md decisions 3, 4, 12; pack Flows). Blocked by sk-zss child 1, docket's typed verdict and dotfiles' guard change (cross-repo, noted).

## Touches
The factory's stage flow for prototyping (review skipped by the type table), dispatch publish and integrate (merge when docket says a typed reason), close-out (the Inbox notice).

## Leaves alone
Production flow; the window.

## How to check
Unit tests: prototyping's stage path skips review; close-out writes one notice per typed merge and none for owner_approved. Live: a form-engine build (personal) merges with no Approve and its notice appears in the Inbox; a skills build still waits for Approve; a personal pull request touching .factory/ waits for Approve.

## Risk or cost
Medium.

## Visual change
No

## Notes
- 2026-12-19 user: From sk-zss.1's build: only build→review and review→publish record head. A fix round's correct→review move doesn't. review→publish still records the final head; if the verdict needs the gate at head after a fix round, add correct→review to HEAD_MOVES here.
- 2026-12-20 user: 2026-12-20 coordinator: in scope here, from dotfiles' dot-hfs build. closeout.py keeps its own verdict allowlist (owner_approved, records_only, near lines 1109 and 1154) and refuses type_personal and type_prototyping. Let approved and require_approval accept docket's typed reasons. Extend .claude/skills/verify-merge-approval (world.py, check.py, mutants.py) so its model covers both typed reasons: merge only at the head docket allowed, and only when docket says that typed reason. Pi and agy delegate to the dotfiles hook, so they need nothing.
