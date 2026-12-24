---
id: sk-3du
title: "Scrub the home path from build documents already committed, and gate against it"
type: chore
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 229: home prefix rewritten to ~ in 227 tracked records (227 → 0); check.py fails on the home path in tracked records; closeout.md notes the rewrite for other repos. History not rewritten."
stage: "end"
---

## For you
Tracked build documents in this public repo stop showing the owner's home path, and a gate keeps new ones out.

## Why now
Dotfiles' coordinator raised it. git grep finds the home path in 222 tracked files under builds/ in skills (brief.md and loop.md, committed 2026-12-13 to 12-17), and in about 22 in dotfiles (12-12 and 12-13). closeout.py publish and records have rewritten the home prefix to ~ since then, so new builds are clean. sk-73e/loop.md, committed 12-17, is the newest affected file. The old files still say it, against the house rule on user names and paths in tracked files.

## Touches
- A one-time records PR here that rewrites the home prefix to ~ in every tracked file under builds/, tickets/, docs/ and notes/. Content otherwise unchanged.
- scripts/check.py (or the dispatch publish check): fail when a tracked file under those folders contains the current home path, so a regression is caught at the gate.
- A short note in dispatch's closeout.md that other repos can run the same rewrite, for their coordinators to use.

## Leaves alone
Git history (no rewrite of past commits), other repos' files.

## How to check
git grep for the home path in those folders finds nothing. check.py fails on a planted file with it, using a fake HOME in the test. The suites pass on both Pythons.

## Risk or cost
Low. A large but mechanical diff in records.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
