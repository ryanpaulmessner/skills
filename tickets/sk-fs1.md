---
id: sk-fs1
title: "house-guard lets mv -t move the docket store away"
type: bug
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
close_reason: "Merged in PR 219: house-guard parses mv like GNU mv (-t, --target-directory, -T, --), so mv -t cannot move the docket store; 419 guard tests pass"
stage: "end"
---

## For you
Pi builds can no longer move the folder that holds docket's owner records or approvals by putting the destination first with mv -t.

## Why now
Reported by docket's coordinator from docket-0hl's review; probed by the skills coordinator on 2026-12-19. In pi/house-guard/check-file.py, removed() treats mv's sources as args[1:-1], so with -t the real source is the last argument and is never checked by holds_store(). Adding these to test.ts gave 3 FAILs (allowed) on main:
- mv -t /tmp/x "$XDG_DATA_HOME/docket"
- mv --target-directory=/tmp/x "$XDG_DATA_HOME/docket"
- mv -t/tmp/x "$XDG_DATA_HOME/docket"

## Touches
- pi/house-guard/check-file.py: removed() works out mv's sources with -t DIR, -tDIR, --target-directory DIR and --target-directory=DIR (every non-option operand except the target), and keeps last-argument-is-destination otherwise.
- Check -T / --no-target-directory and -- handling too.
- test.ts: the three cases above block with the owner refusal. Moving a file out of the store's parent folder stays allowed, as test.ts already expects.

## Leaves alone
Dotfiles' Claude Code hooks (report there if docket-owner.py has the same gap).

## How to check
node pi/house-guard/test.ts passes with the new cases.

## Risk or cost
Low. It's a guard tightening, with tests.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
