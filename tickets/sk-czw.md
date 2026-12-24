---
id: sk-czw
title: "closeout: tip-merge a coordinator's open PR, and accept docket's approval_carried"
type: feature
status: closed
priority: 2
parent: null
blocked_by: ["docket-p9m.10","docket-p9m.8","dot-i65"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #247: tip-merge gates a base merge before pushing and approved accepts docket's carried approval; mutant anchors follow the installed guard."
stage: "end"
---

## For you
When a PR's base moves while it waits for your Approve, the coordinator brings it up to date with one command, and your approval carries across that clean merge, so you don't approve the same change twice.

## Why now
Owner-approved merge-strategy spec in docket (docket docs/specs/merge-strategy.md, decisions 11 and 23; breakdown approved in docket-q-d8480292c2152481), asked for by docket's coordinator 2026-12-19. Docket-p9m.8 defines the carried approval; docket-p9m.12 (the live-week measurement) depends on this ticket.

## Touches
- (a) closeout.py: a tip-merge command for a coordinator's open PR. It merges the base tip with --no-ff and no edits, reruns the repo's gate at the merged head, and pushes the branch. When git stops (conflict) or the gate fails, it aborts the merge and sends the build a round. It refuses a PR that is only behind (no conflict and nothing failing), which needs no merge.
- (b) closeout.py approved: accepts docket's new reason approval_carried (field approved_head, the head the owner approved before the carry), and prints docket's blocked reason (field blockers) as a refusal with its blockers.
- closeout.md for both; verify-merge-approval model and mutants for (b).

## Leaves alone
docket, the merge guard hook (dotfiles) unless docket's reason requires it (then route there), the publish flow.

## How to check
Tests: tip-merge on a clean base move merges, reruns gates, pushes; on a conflict or a failing gate it aborts, pushes nothing and sends a round; on a PR only behind it refuses. approved accepts approval_carried at the pinned head and refuses blocked with the blockers listed. verify-merge-approval check and mutants pass. Dispatch suites pass on both Pythons.

## Risk or cost
Medium: it touches the approval path. verify-merge-approval is required.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: docket-p9m.8 merged (docket #420). Shape: docket pull show --json adds reason 'approval_carried' with approved true and key approved_head (40-hex, the head the owner approved), present only with that reason. approved_at is that approval's time. version stays 1, and every other answer keeps its six keys. Exit 0. Text: 'Approved by owner for A, carried to H: every commit since is a clean merge of the base branch'.
- 2026-12-19 user: Outside pieces: dotfiles dot-i65 (merge-approval.py accepts approval_carried with a 40-hex approved_head and head equal to the pin). docket-p9m.10 adds reason 'blocked' (approved false, blockers: array of local or foreign ticket IDs, present only with that reason; version 1; exits nonzero like other refusals; an unreadable foreign blocker answers 'unavailable'; records-only is exempt).
- 2026-12-19 user: dot-i65 (merge guard accepts approval_carried) is building in dotfiles t315.
- 2026-12-19 user: From sk-mar's build: verify-merge-approval's hand-copied docket pull model is behind docket's pull code (including 9daab81d, the approval carry). sk-czw already changes that skill for approval_carried and blocked; reconcile the model with docket's current pull code there (maintain-formal-verification-skill).
- 2026-12-19 user: docket-p9m.10 merged (#422): blocked has approved false, approved_at null, blockers (open IDs) only with that reason; exit 0. unavailable exits 1. Records-only is exempt; a branch naming no ticket gets no check.
