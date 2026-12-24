---
id: sk-4wr.10
title: "closeout.py approved and regate refuse after the base moves: GitHub baseRefOid is not the base tip"
type: bug
status: closed
priority: 2
parent: sk-4wr
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 124 merged: approved and regate compare the gate record with the fetched base tip only. Verified live on pull request 123 before merge."
---

## For you
A pull request you approved can be merged after another one merged first: the coordinator re-runs the gates on the new base with regate and the merge check accepts it, with no fresh Approve.

## Why now
Regression from sk-4wr.7 (pull request 122, merged 2026-12-16). The merge check and regate compare the fetched base tip with the baseRefOid GitHub reports for the pull request. GitHub does not update that value when the base branch moves. Seen on pull request 123: main was at 16e5bd6, baseRefOid still c9c24ab, and regate refused twice with "base moved during lookup; retry regate". Every repo that merges through closeout.py approved is affected as soon as a base moves. The tests used a fake forge that reported a live value.

## Touches
skills/dispatch/scripts/closeout.py: require_gates compares the gate record base with the fetched base tip only; check_regate drops its baseRefOid check. test_closeout.py: the fake reports a stale baseRefOid, as GitHub does.

## Leaves alone
Everything else in approved, regate, publish and install. The head checks.

## How to check
Tests with a stale baseRefOid: regate passes and approved prints the pinned command. Live: regate then approved on pull request 123.

## Risk or cost
Small. The fetched base tip is the stronger check.

## Visual change
No
