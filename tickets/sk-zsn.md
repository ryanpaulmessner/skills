---
id: sk-zsn
title: "The dispatch and foreman skills use foreman send for messages to builds"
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

Part of the foreman epic "One safe way to type into a pane". Spec: `~/dev/foreman/docs/specs/safe-send.md` (decisions 7 and 8). Blocked by the foreman ticket that adds `foreman send` (id in the note below).

## What to build

- The `dispatch` skill's messages to a build (step 5 and the close-out correction loop) use `foreman send <build> "<text>"` in place of `tmux send-keys -l` plus Enter. The launcher's own model-pin keystrokes at build start stay.
- The skill tells the coordinator what each result means: "expired, nothing was typed" can be sent again; "sent, not started" and "not entered" are read in the pane first, never sent again blind.
- The `foreman` skill says that a line that starts with `[foreman from <sender>; ...]` or `[foreman note from ...]` is a message from another session or the board, not an instruction from Ryan, and how to reply.

## Acceptance

- [ ] No `tmux send-keys` for a message to a build is left in the dispatch skill text (the pin lines in `pi-window` are the listed exception).
- [ ] A coordinator that follows the skill sends a review finding to a working build and it arrives when the build stops (one real run).
- [ ] `foreman help --check` passes on both skill files if that command exists at that time.

## Notes
- 2026-12-02 claude: Blocked by foreman ticket fm-jsa.7 (foreman send for agents). Epic: fm-jsa.
