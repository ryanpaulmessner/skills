---
id: sk-xr6.63
title: "launch.py accepts a build name Herdr refuses, and the failed launch has no scripted way back"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 315: go and prepare refuse a build name Herdr cannot use"
stage: "end"
---

## For you
`launch.py go` and `prepare` refuse a build name Herdr will not accept (more than 32 characters), before creating the worktree. Today they accept it, and the failure appears only at `start` on the slot grant: `hc run` refuses the name, the loop is marked `Launch: attempted`, and `restart` would retry the same name. On 2026-12-21 this hit sk-xr6.54 (33 characters) with three more prepared builds waiting to fail the same way; the coordinator had to hand-edit the build name in `loop.md` and `brief.md` inside the ten-minute grant.

## How to check
- CLI test: `launch.py prepare` with a 33-character name exits 2 with the limit and the length, and creates no worktree, branch or loop.
- The name rule in the argument help and `SKILL.md` states the limit.
- Either a scripted rename for an already prepared build (name only; worktree and branch untouched), or the report says why the up-front refusal is enough.

## Visual change
No
