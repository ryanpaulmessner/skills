---
id: sk-0kq.2
title: "Research: what each harness supports for choosing and switching models"
type: decision
status: closed
priority: 2
parent: sk-0kq
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Resolved by research (builds/sk-0kq.2/report.md): claude, pi, agy and codex all take a model at start and can resume on another; in-place /model is not the switch for claude and agy (saved as a global default); see the note for guards."
---

## For you
Wayfinder decision (research) on map sk-0kq. Nothing is built from it.

## Why now
Charted from round 1 (sk-q-3f7368767e34244f, answered "yes to all").

## Touches
Planning only.

## Leaves alone
Code.

## How to check
A resolution note records the answer and the ticket is closed.

## Risk or cost
Planning cost only.

## Visual change
No

## Details
## Question
For claude-code, pi, agy (and codex if usable), find how a session's model is chosen at start (flags, settings), whether it can switch model or provider in place, how a session resumes on another model, and what guard or hook each one needs (house-guard, agy hooks, Claude Code hooks). Include what coordinator-start and launch.py do today for each. Local sources and primary docs.

## Notes
- 2026-12-18 user: Resolved (research, report builds/sk-0kq.2/report.md): claude, pi, agy and codex all take a model at start and can resume on another model (claude and codex documented; pi and agy unconfirmed whether --model beats the recorded one). In-place /model switching exists, but claude and agy save it as a global default, so it must not be the switch. Guards: claude hooks are global; pi house-guard via settings packages; agy only per build worktree (launch.py), so agy can't serve coordinators or chats until a guard covers them; codex has no house guard. coordinator-start allows only claude or pi and never records the model; launch.py --self builds refuse restart/fallback (sk-kq3). Ready to close.
