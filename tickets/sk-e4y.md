---
id: sk-e4y
title: "Skills scripts run under Python 3.9 or say clearly which Python they need"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 97 at head 1261a72: house scripts run on Python 3.9 (shared house_toml reader, 3.9 timestamp parsing, regression guard, minimum stated in AGENTS.md). Suites pass under CPython 3.9.25 and the current Python, rerun by the coordinator. Not run on the second machine."
---

## For you
On a machine whose default python3 is 3.9, the coordinator scripts either work or stop with one clear line naming the Python they need, instead of an import error in the middle of a wake-up.

## Why now
Found 2026-12-15 while finishing the adoption on the second machine (sk-g3x): its python3, in login and non-login shells, is the system 3.9.6 (a newer one is installed but not first on PATH). closeout.py, go-state.py, scripts/check.py and scripts/sync.py import tomllib, which exists only from Python 3.11, so a coordinator there cannot read its board or close out. The launcher itself runs. The pi guard checker was already made 3.9-compatible in sk-gu6 for the same reason.

## Touches
- skills/dispatch/scripts/go-state.py, closeout.py, launch.py and their helpers; scripts/check.py, sync.py, link.py: one small shared way to read the two TOML files they need (docket config 'repos' list, catalog.toml) that works on 3.9, or a single version check at the top of each entry script that prints the needed version and how the house finds a newer interpreter
- Decide and state the house minimum Python in AGENTS.md
- Any other 3.10+ syntax or API the scripts use (match statements, removeprefix is 3.9, Path.is_relative_to is 3.9, zip strict is 3.10): find by running the test suite under 3.9

## Leaves alone
Behaviour of every script on a current Python. The guard's own checker (already 3.9).

## How to check
- The unittest suites for skills/dispatch/scripts and scripts/ pass under a real Python 3.9 interpreter (state how it was obtained), and still pass under the current one.
- On the second machine: python3 skills/dispatch/scripts/go-state.py runs in a docket repo.

## Risk or cost
A hand-rolled TOML reader could misread a config the real parser accepts; keep it to the exact shapes needed and refuse anything else.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
