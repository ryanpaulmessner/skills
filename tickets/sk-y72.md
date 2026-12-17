---
id: sk-y72
title: "pi-window saves the build's last screen when Pi exits"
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

Part of the foreman epic "Recovery after a restart". Spec: `~/dev/foreman/docs/specs/session-recovery.md` (decision 7). Blocked by the foreman ticket that makes `foreman session capture` end a default-server session with the reason "exited" (id in the note below).

## What to build

The `pi-window` launcher (dispatch scripts) calls `foreman session capture` right after the Pi command ends and before it prints "[pi exited] press enter", in window mode and in pane mode. The call is bounded (a few seconds) and its failure never stops the launcher: the "[pi exited]" line always prints, because `pi-wait` reads it.

## Acceptance

- [ ] A Pi build that exits leaves a screen on the board saved "when the agent exited", and its session row ends with the reason "exited".
- [ ] With the board down, the launcher still prints "[pi exited] press enter" within 5 s of the exit.
- [ ] `pi-wait` still returns EXITED for a build that quit without its marker.

## Notes
- 2026-12-02 claude: Blocked by foreman ticket fm-eww.2 (save the last screen while a session runs and when its agent exits). Epic: fm-eww.
