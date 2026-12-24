---
id: sk-xr6.5
title: "Docket, dotfiles and form-engine run on the shared factory"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-xr6.4"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-19
close_reason: "Merged in PR 209: repos carry .factory/imports/house.yaml (OFS import + x-house differences), checked by check.py and loaded by launch.py prepare; skills' own file added. Drafts for docket, dotfiles, form-engine routed to their coordinators."
stage: "end"
---

## For you
Each of docket, dotfiles and form-engine gets a short factory file naming itself and its local differences (docket: the Mac check on work_mac), and its coordinator follows the shared factory.

## Why now
Phase 1 of the approved factory spec (sk-q-513162cfe0b2273f, breakdown sk-q-9336feedabb90a82). Spec: docs/specs/factory.md (pack: docs/specs/factory.design.md).

## Touches
A per-repo factory file in each repo; their coordinators' startup.

## Leaves alone
Each repo's code; the shared factory's stages.

## How to check
Each repo's file passes the factory check. A docket build's ticket shows its current stage in the docket window, and its loop record has a full stage log.

## Risk or cost
Medium: three coordinators switch. Start only after five skills builds pass the whole flow with complete stage logs (spec decision 4).

## Visual change
No

## Details
Decisions 2 and 4 of the spec.

## Notes
- 2026-12-18 user: Clean factory builds since sk-xr6.4 merged: 1 (sk-3yv, PR 198).
- 2026-12-19 user: Clean factory builds since sk-xr6.4 merged: 3 (sk-3yv PR 198, sk-em2 PR 199, sk-m5k PR 200).
- 2026-12-19 user: Clean factory builds since sk-xr6.4 merged: 4 (sk-3yv, sk-em2, sk-m5k, sk-i4k.1 PR 201).
- 2026-12-19 user: Clean factory builds since sk-xr6.4 merged: 5 (sk-3yv, sk-em2, sk-m5k, sk-i4k.1, sk-d4n PR 203). Condition met; building the skills side and drafts for the other repos.
