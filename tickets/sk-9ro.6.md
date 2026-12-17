---
id: sk-9ro.6
title: "devserve tmux backend: every real-service test fails with 'tmux window identity changed' on tmux 3.8"
type: bug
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
close_reason: "Merged in pull request 21 (9669db0). Cause: tmux 3.8 clears pane_pid on a retained dead pane; ownership now also compares the pane id recorded at launch. Real-service suite 44/44 on this machine three times (twice by the build, once by the coordinator); negative control shows the foreign-window and wrong-socket tests fail with the checks disabled. Not run: macOS, tmux older than 3.8."
---

## What happened
2026-12-13, this machine (Omarchy, tmux 3.8, Postgres reachable as postgres over TCP): `DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts` ran 43 tests, 29 failed. All 29 are in test_tmux_integration.TmuxIntegrationTest and all carry the same message:

    AssertionError: 1 != 0 : devserve: tmux window identity changed; refusing to touch it or its database

The 14 other tests passed, including the systemd real-service lifecycle (up, ls, logs, down, down --drop-db, gc). Two runs gave the same result. Afterwards: no devserve units, no devserve_test databases, no previews. Full log: builds/sk-9ro.4/evidence/integration-2026-12-13.log (git-ignored, main checkout).

Not known: whether the tmux suite ever passed on Linux (it was built for macOS in sk-99j), and whether the cause is tmux 3.8's output format, the identity check itself, or the test fixture.

## What to build
Diagnose with the diagnosing-bugs skill: reproduce with the single test test_backend_override_runs_in_scratch_tmux, find what the identity check compares and which side changed. Fix the cause; do not loosen the check that protects a foreign window and its database.

## Acceptance
- [ ] Root cause named with evidence (the two values compared, and why they differ on tmux 3.8)
- [ ] The full DEVSERVE_INTEGRATION=1 suite passes on this machine, 43 of 43, twice
- [ ] The foreign-window and wrong-socket safety tests still fail when the check is removed (the check still does its job)
