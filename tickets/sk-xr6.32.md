---
id: sk-xr6.32
title: "hc contract check covers every hc call the house scripts make"
type: bug
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR #280: the hc contract exercises all 22 house call shapes on the installed hc, and a static scan fails on an uncovered call."
stage: "end"
---

## For you
When hc is upgraded, the contract check exercises every hc command and output shape that the house scripts rely on, against the real installed hc. A change like hc 0.1.23's exec change fails the check, instead of breaking a script silently.

## Why now
2026-12-20, owner via docket-chat: docket's Mac updater broke silently on hc 0.1.23. hc exec forwards stdin only with -i, and --json returns stdout and stderr base64-encoded (probe: {"stdout":"b3V0Cg==",…}). docket's tests faked the old shape, so enrolled Macs never checked in (docket-mac). sk-d0k's hc-contract.py checks run, send, get, read, wait, ls, label, kill and rm, but not exec, keys, interrupt or every JSON field the scripts read. Owner wants this fixed.

## Touches
skills/dispatch/scripts/hc-contract.py: add every call shape the skills scripts use. Today's count: run 112, send 51, get 24, keys 14, read 9, ls 15, label 8, kill 8, wait 3, rm 3, interrupt 1, exec 1 (coordinator-start's claude --session-id probe, plain output). Cover the flags they pass and the JSON fields they read, against the real hc.
A static scan test (in the dispatch suite) lists each hc subcommand and flag set that appears in skills/dispatch/scripts, coordinator-start and pi/house-guard, and fails when hc-contract.py doesn't cover one. Then a new hc call can't land unchecked.
A read-only scan of dotfiles hooks and docket for hc calls, listed in the report for their coordinators.

## Leaves alone
Docket's and dotfiles' own fixes: route those. hc itself.

## How to check
hc-contract.py passes on hc 0.1.23. Run against a faked old exec shape, it fails and names exec. Adding an uncovered hc call to a script fails the scan test.

## Risk or cost
Small to medium.

## Visual change
No
