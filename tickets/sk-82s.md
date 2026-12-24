---
id: sk-82s
title: "launch.py resume: continue a build's own session in a new terminal and record it"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-p8u"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR 171 (launch.py resume, loop_record --terminal) and PR 174 (launch.md and recovery.md lines)."
kind: feature
---

## For you
When a build's terminal is closed but its session is worth keeping, `launch.py resume <ticket>` reopens that same conversation in a new terminal, with the build's own Herdr space and the ticket label. It records the new terminal in loop.md (`Previous terminal`, then `Terminal`), so go-state, the stop hook and close-out follow the live build.

## Why now
docket's coordinator (t2j6), 2026-12-18: after you closed 14 build tabs, it resumed each build by hand (`agy --conversation <id>` in a new terminal, own herdr.space). loop.md still names the old terminal (for example docket-vbl: t2kr, now t2nr). go-state's unreported() sees that old terminal as finished and flags a build that is actually working on a send-back, so the stop hook keeps blocking. launch.py has no verb for this. `round` and `restart` start a fresh session, and coordinators don't hand-edit loop.md. The same happened in skills on 2026-12-17: sk-mav's Pi session quit and was replaced by an agy terminal started by hand.

## Touches
- `skills/dispatch/scripts/launch.py`: a `resume` verb that finds the session id (Pi: `pi --session <id>`, printed when Pi exits; agy: `agy --conversation <id>`), starts it with the same labels and placement as `start`, installs the agy guard, and records `- Previous terminal:` and the new `- Terminal:` through loop_record.
- Optional: `loop_record.py update --terminal <address>` for a build already resumed by hand.
- go-state's unreported() reads the current Terminal. `recovery.md` and `launch.md` say to resume through launch.py.

## Leaves alone
`restart` (fresh session, same brief) and `round`.

## How to check
Fakes: `resume` on a finished Pi build or agy build starts the right command in a new terminal with `ticket=` and `herdr.space=<build name>`, and loop.md shows both terminals. go-state follows the new one and the old one is not flagged. Live: resume a scratch agy build and `hc wait` returns on it.

## Risk or cost
Low to medium: launcher and loop-record code shared by every repo.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-18 user: Held skill text (owner hold sk-q-2a860a5fd298f16d), removed from the PR in 53adfe8, to restore with live wording tests after a Pi reset. launch.md (in the launch command block): '# Resume a finished build's own session in a new terminal' / 'python3 "$D/launch.py" resume <ticket>'. recovery.md: one line: 'Closed build terminal worth keeping: run launch.py resume <ticket> from the main checkout to reopen the build's own session in a new terminal and record it in loop.md; if already resumed by hand, record it with loop_record.py update <ticket> --terminal <address>.'
