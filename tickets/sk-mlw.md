---
id: sk-mlw
title: "launch.py restart logs recovery resume_at build for a build in correct, so Foreman still reads it as held"
type: bug
status: in_progress
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-xr6.91
labels: []
created: 2026-12-23
closed: null
close_reason: null
stage: "review"
---

## For you
Foreman predicted no next stage when sk-xr6.91 moved correct → review.

## Why now
The stage change at 2026-12-24T02:41:34Z disagreed with the runner in Phase W. It breaks the agreement streak.

## Touches
Replay this change using the pinned table and these recorded inputs:

- stage log index 5
- input recovery_resume
- state held
- clear false
- visible false (current ticket; past labels not recoverable)
- recovery target building

Foreman disagreement: sk-xr6.91, stage log index 5, 2026-12-24T02:41:34Z

## Leaves alone
The coordinator's build, its stage and its approvals. This was observation only.

## How to check
Open `builds/sk-xr6.91/loop.md` and match the `watch` line to stage log change 6. Replay its inputs and compare the destination.

## Risk or cost
A missing fact or a missing rule can prevent the runner from taking over safely. The record is from Foreman 0.1.0 with factory digest `1b6295ee0a129c6b08efe1b2210f266afdea4a55c659ed480d67edc9a7abbd67`.

## Visual change
No

## Notes
- 2026-12-23 docket: Backlog: Created without an approved epic
- 2026-12-23 user: Cause (coordinator, 2026-12-24): builds/sk-xr6.91/loop.md rows 47 and 56 are recoveries written by launch.py restart with resume_at 'build' while the stage is 'correct' (a fix round). The runner reads the 02:33:39 hold as not cleared (state held, recovery target building), so the 02:41:34 correct -> review move disagreed. Fix: restart's recovery should resume at the build's current stage (correct for a fix round, build otherwise), with a test; check the same for resume and fallback. sk-xki (typed events) doesn't cover this.
