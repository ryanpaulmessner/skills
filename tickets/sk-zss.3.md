---
id: sk-zss.3
title: "Stage log records a head-bound check entry for every gate run and review verdict"
type: task
status: closed
priority: 1
parent: sk-zss
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #268"
stage: "end"
---

## For you
Each gate run and each review verdict leaves one stage-log entry naming the exact head it judged, so docket can tell, for every merge type, whether the gate and review passed at the head being merged: after a clean tip merge, after a fix round, and in a prototyping project that skips review.

## Why now
docket-bzn (merge verdict by type) found three cases with no head-bound evidence after sk-zss.1: a gate rerun after a clean tip merge (writes gates.json only), a fix round re-gate (correct→review has no head), and prototyping, which skips review.

## Touches
skills dispatch: loop_record.py (a new `check` entry kind, parsed and kept out of stage tallies), closeout.py (gate, publish gate run, regate and tip-merge reruns write a gate check), the coordinator review verdict (pass at publish, findings at round, sent back at round --sent-back writes a review check), tests, verify-factory-stage-log if it reads entry kinds.

## Leaves alone
Stage moves and their head field (sk-zss.1); docket's reader (docket-bzn and its follow-up).

## How to check
Tests: each gate run writes one check entry with its head and result; a failing gate writes result fail; a review pass, findings and sent back each write one; older logs without check entries still parse; tally ignores them as stage moves.

## Risk or cost
Small. The wire shape below is a contract with docket.

## Visual change
No

## Details
Wire shape (a `- Stage log:` JSON line in loop.md, like moves and events):
{"at": "<UTC ISO, Z>", "kind": "check", "check": "gate" | "review", "head": "<40-hex>", "result": "pass" | "fail" (gate) or "pass" | "findings" | "sent-back" (review), "stage": "<stage at the time>", "foreman": "<terminal>", "evidence": "<gates.json path or review document path>"}
One entry per run, appended; the latest entry for a head wins. A gate with no head (not a git worktree) is refused, never written headless.

## Notes
- 2026-12-19 user: From docket-bzn (2026-12-19): (1) review→try-it→publish logs no review check, so the review verdict must write its check when it's reached, not on the publish move. (2) The pushed head isn't the gated head: publish adds a documents commit and may merge the base. Publish writes a gate check for the head it pushes, with an added key 'tested': the 40-hex head the gates ran at. It's present only when it differs, and only when sk-mar's rule allows the carry: tip and tested trees differ only in the documents commit's paths, after a clean base merge. Otherwise publish reruns the gates and writes a plain check.
