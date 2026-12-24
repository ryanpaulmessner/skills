---
id: sk-98x
title: "Accept docket's records_only verdict: merge tickets-only PRs without Approve"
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
closed: 2026-12-19
close_reason: "Merged in PR 223: closeout approved accepts docket's records_only verdict at the pinned head (approved_at null or absent); hand-over and queue still refuse it (follow-up sk-2vn). verify-merge-approval: no rule breaks, 22/22 mutants caught."
stage: "end"
---

## For you
With records_merge on, a pull request that changes only tickets/ into a project's work branch merges after its required checks, without waiting for your Approve. Every other PR still needs Approve.

## Why now
The owner gave Go on docket-0my: 'the coordinator may merge a tickets-only pull request into the work branch without Approve', opt in per project with records_merge = true on the default branch. Docket now answers docket pull show with reason records_only (approved true, approved_at null) only when:
- every changed path, both sides of renames included, is under tickets/
- the target is the work branch
- the full file list was read
- required checks pass

Nothing loosens until the guards accept that reason. Proposal and tests: ~/dev/utils/docket/builds/docket-0my/report.md, 'Guard proposals'.

## Touches
- skills/dispatch/scripts/closeout.py require_approval (line ~1048): accept reason records_only with approved_at null or absent, at the pinned head. owner_approved is unchanged.
- .claude/skills/verify-merge-approval: world.py, check.py, mutants.py and SKILL.md's ExactRecord rule gain the records_only verdict. Run the skill; it must report no rule breaks, and the mutants must still be caught.
- pi/house-guard/test.ts: the records cases from docket-0my's proposal. index.ts is unchanged.
- skills/dispatch/closeout.md: merge after records_only without an Approve ask, and say when that applies.

## Leaves alone
- dotfiles' merge-approval.py: dotfiles files its own half.
- The house AGENTS.md merge rule wording: the owner decides that text.

## How to check
- closeout.py approved prints the pinned merge for a records_only pull and refuses one with approved_at set, a moved head or --auto.
- verify-merge-approval/check.py: no rule breaks.
- node pi/house-guard/test.ts passes against the patched dotfiles hooks.
- Both Python suites pass.

## Risk or cost
High. It loosens the merge guard. It lands only after the dotfiles half, and only with the owner's Go and review.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Dotfiles half: dot-27u (merge-approval.py, agents/README.md, and the records-only exception in the shared ~/dev/AGENTS.md and dotfiles AGENTS.md). Land this after dot-27u merges.
- 2026-12-19 user: dot-27u merged (dotfiles PR 123, f8996d2): merge-approval.py accepts reason records_only with approved_at null or absent at the pinned head. Hold released.
