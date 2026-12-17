---
id: sk-9ro.4
title: "Local Postgres works for devserve previews on this machine"
type: task
status: closed
priority: 2
parent: sk-9ro
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Role exists and works (createdb, query, dropdb verified 2026-12-13). Setup step merged in dotfiles pull request 33 (dot-ttt.33): 'task install:postgres-role', and 'postgres-role.sh doctor' passes on this machine. Integration suite run and recorded: systemd and unit tests pass, the tmux backend suite fails (sk-9ro.6)."
---

## Problem
On this machine `psql -l` fails with 'role "rpmessner" does not exist' (2026-12-13). devserve copies or creates a database per preview, and the Phoenix apps need one to boot, so no preview can start.

## What to build
A Postgres role for the user that can create and drop databases, set up the way the dotfiles install does it for this platform (so a rebuilt machine gets it too). Creating the role needs the owner's go-ahead: it is a system change outside this repo.

## Acceptance
- [ ] `psql -l` and `createdb`/`dropdb` of a scratch database work as the user, with no password prompt
- [ ] The step is recorded where the machine setup lives (dotfiles), not only done by hand
- [ ] devserve's opt-in integration suite (DEVSERVE_INTEGRATION=1) runs on this machine; its result is recorded here (this also covers the live checks left open by sk-qvy and sk-7on)

## Notes
- 2026-12-13 user: 2026-12-13 16:54: the owner ran 'sudo -u postgres createuser --createdb rpmessner'. Verified: role exists with createdb and without superuser; createdb, a query and dropdb of a scratch database worked with no password prompt; no scratch database remains. Open: the step recorded in dotfiles (sent to the dotfiles coordinator, t1), and the integration suite run.
- 2026-12-13 user: Dotfiles step filed as dot-ttt.33 (dotfiles pull request 32), per the dotfiles coordinator. docket-dnc.39 will make docket show stale claims itself; go-state.py can be removed once it lands.
- 2026-12-13 user: Integration suite run on this machine, twice, same result: 43 tests, 14 pass (all systemd and unit tests), 29 fail, all in the tmux backend suite with 'tmux window identity changed' (filed as sk-9ro.6). No units, databases or previews left behind. Log: builds/sk-9ro.4/evidence/integration-2026-12-13.log. Remaining here: dot-ttt.33 merged in dotfiles.
