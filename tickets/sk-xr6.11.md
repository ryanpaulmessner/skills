---
id: sk-xr6.11
title: "Formal check: nothing integrates without the owner's Approve on the current head"
type: task
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 204: verify-merge-approval runs the real closeout.py approved and merge guard against a fake world under every order of changes (ApprovedMerge, VerifiedPin, ExactRecord, ExactGates, ChecksPass); 19 mutants caught."
stage: "end"
---

## For you
A repo-local verify skill that model-checks the approval rule: no path reaches integrate (a merge) unless the last owner Approve names the current PR head. You start the formal-verification skill on it; it is not built by a build session.

## Why now
sk-xr6.6 asked for this property, but the owner's session built verify-factory-stage-log (stage log against factory.yaml) instead, and that skill lists approval as not covered. Owner answer sk-q-0a5c823a822094b8 (2026-12-19, option A): close sk-xr6.6 with the stage-log skill and file this separately, to start later.

## Touches
A repo-local verify skill under .claude/skills/. Model: closeout.py approved (require_approval, the pinned merge command), docket pull show at the pinned head, a push that changes the head, and send-back.

## Leaves alone
Dispatch and docket behaviour.

## How to check
The skill holds the property on the current code, and fails when the head check is broken in a scratch copy (for example, approved ignores headRefOid).

## Risk or cost
Low; needs the owner to start the skill.

## Visual change
No
