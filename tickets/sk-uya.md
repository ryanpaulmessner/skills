---
id: sk-uya
title: "Pi builds report their state: foreman-wait uses foreman session report, pi-window loads it"
type: task
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-02
closed: null
close_reason: null
---

Part of the foreman epic "Session status you can trust". Spec: `~/dev/foreman/docs/specs/session-status.md` (decision 5). Blocked by the foreman ticket that adds `foreman session report` (id in the note below).

## What to build

- The `foreman-wait` Pi extension (`pi/foreman-wait`) reports through `foreman session report`: working at the start of a turn, idle when a turn ends with nothing asked, waiting with a kind (question, permission, usage_limit). Each report carries a counter that grows; only the latest state is sent when reports queue up. Today it finds its session by window name and its "working again" report is refused for builds.
- If the board cannot be reached the extension stays silent (one warning in the Pi UI, as today).
- `pi-window` (dispatch scripts) loads the extension for each build it starts, in window mode and in pane mode. Ryan's Pi settings file is not changed.

## Acceptance

- [ ] The extension's state table test covers working, idle and each waiting kind, and the counter.
- [ ] A build started by `pi-window --pane` shows "Waiting on you" on the board within 5 s of a confirm prompt, with no `pi-wait` running, and Idle within 10 s of a turn that ends with nothing asked.
- [ ] A build started with the board down runs as before.
- [ ] `~/.pi/agent/settings.json` is not changed.

## Notes
- 2026-12-02 claude: Blocked by foreman ticket fm-w7e.5 (the board takes status reports from an agent). Epic: fm-w7e. The foreman ticket fm-w7e.6 (one hour check) waits on this ticket.
