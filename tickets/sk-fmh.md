---
id: sk-fmh
title: "house-guard: show docket-owner's reason when it refuses on a git timeout"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #258"
stage: "end"
---

## For you
When Pi's guard refuses because git didn't answer in time, the message says so, instead of the generic 'ask the owner' text.

## Why now
dotfiles dot-zxb: docket-owner.py now raises GitTimeout, a QueryFailure and so a ValueError, when git doesn't answer within 2 s, with a message naming git. pi/house-guard/check-file.py catches ValueError and prints its generic owner refusal, so Pi users lose the git message. The verdict (refuse) is unchanged.

## Touches
pi/house-guard/check-file.py: when the ValueError is docket-owner's QueryFailure, including GitTimeout, print its message and keep the refusal. test.ts: a timed-out git query refuses with a message naming git.

## Leaves alone
The verdict, and dotfiles' docket-owner.py.

## How to check
node pi/house-guard/test.ts passes with the new case.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
