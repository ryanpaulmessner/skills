---
id: sk-qvy
title: "devserve integration tests assume no other previews exist"
type: task
status: closed
priority: 3
parent: sk-9ro
blocked_by: ["sk-9ro.5"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-10-20
closed: 2026-12-13
close_reason: "Last line shown 2026-12-13: with a real, unrelated We Go Next preview running (owner try-it-sk-9ro.5, port 4120), the coordinator's DEVSERVE_INTEGRATION=1 run passed 46 of 46 (at sk-nda.3 close-out), and the preview was listed unchanged afterwards. Row filter merged in pull request 12."
---

## What to build
The real-service integration tests (systemd and tmux) assert on `devserve ls --json` rows without filtering to their own scratch app, so any live preview on the machine (e.g. a foreman build's preview) fails three tests: copied-preview lifecycle (row count), port-range exhaustion (ports list) and backend override (rows[0] backend). Filter rows to the test's app in the shared helper.

## Acceptance
- [ ] With an unrelated preview running, `DEVSERVE_INTEGRATION=1` suite passes (41/41).
- [ ] No test asserts on rows from other apps.

## Notes
- 2026-12-13 user: Row filter merged (pull request 12). The real-service suite now runs on this machine (44/44 with no other preview). Left open for one line: the suite passing while an unrelated real preview is running, which needs a registered app (sk-9ro.5).
