---
id: sk-xr6.28
title: "Builder rules: run the recorded gates in their own terminal"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR #271: builder rules run the recorded gates in their own terminal; drill 1/3 to 3/3."
stage: "end"
---

## For you
A build's final gates run once and finish. A tool timeout no longer cancels them.

## Why now
2026-12-20: sk-xr6.25's first gate run was cancelled by the bash tool's 300-second timeout, and sk-yrv's after 1000 seconds, each leaving no receipt. The dispatch suite takes 10–14 minutes, and gate lists often run it twice. Other builds, sk-xr6.22 and sk-xr6.21, worked out on their own to run closeout.py gate in a separate Herdr terminal. Coordinator friction: each lost run costs a build about 20 minutes.

## Touches
factory/workers/builder/worker.md: one line. Run closeout.py gate in its own terminal (hc run), wait on that terminal, and never run it inside a tool call with a timeout. Check that dispatch's brief template doesn't contradict it.

## Leaves alone
The gates themselves; closeout.py gate.

## How to check
3 fresh Sol sessions, given the builder rules and a brief whose gates take 15 minutes, all plan to run the gate in a separate terminal. Record the count before the line is added.

## Risk or cost
Small.

## Visual change
No
