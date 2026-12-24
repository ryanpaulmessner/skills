---
id: sk-xr6.40
title: "Gates outlive an outer cancel because they run in their own OS session"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-21
close_reason: "Merged in PR 301 at 66bbdb5: gate groups stop when their caller dies; gates passed at the published head."
stage: "end"
---

## For you
When something that started a gate is cancelled or times out, the gate stops with it. Nothing keeps running gate commands unseen after its caller gave up.

## Why now
2026-12-20, foreman coordinator, from the fm-0v5.7 build. closeout.py run_gate (lines 57-80) starts each gate with start_new_session=True. It kills that group itself on its own timeout. But when an outer caller hits its hard timeout and kills its own process group, the gate's group isn't in it and may keep running. The runner treats an outer timeout as result-unknown and never replays it, so a surviving gate is invisible load at best. At worst it writes a receipt or changes a worktree after its caller gave up. This must be settled before the runner drives builds live.

## Touches
skills/dispatch/scripts/closeout.py run_gate and its callers (gate, publish, regate, tip-merge). Start with a scratch probe: hang a nested gate, cancel it from outside (SIGTERM and SIGKILL of the caller, and of the caller's group), and record what survives. Then make cancellation reach the gate group. For example, forward SIGTERM and SIGINT to the gate group and clean up at exit, or use a parent-death signal where the OS has one; on macOS, record the limit. A SIGKILL of the caller can't be caught: document what's left, and make a later gate or publish detect and refuse a stale running gate.

## Leaves alone
Gate timeouts and kill grace, which already work for run_gate's own timeout.

## How to check
A scratch CLI test: a gate whose command sleeps. SIGTERM to the caller leaves no process from the gate group. SIGKILL of the caller leaves a state the next gate or publish detects and reports. Run the probe on Linux; say what was tested.

## Risk or cost
Small to medium: process handling on two OSes.

## Visual change
No
