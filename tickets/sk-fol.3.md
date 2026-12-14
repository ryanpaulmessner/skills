---
id: sk-fol.3
title: "Delete the tmux build scripts and the foreman-wait extension"
type: chore
status: closed
priority: 2
parent: sk-fol
blocked_by: ["sk-fol.1","sk-fol.2"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Old tmux and board transport, the foreman-wait pi extension and session-launch templates deleted; no skill names a foreman service verb or a deleted script; checks pass; foreman units still disabled. No pi link to the extension existed on this machine."
---

## What to build

Spec decision 20. Delete the tmux launcher and wait scripts, the pane helpers, the board sender script, the pi `foreman-wait` extension and the session-launch templates. Remove the "Board parked" banners that the rewrites made obsolete.

## Acceptance

- [ ] No tmux launcher, wait script, pane helper, board sender or `foreman-wait` extension remains in the repo.
- [ ] A search of the skills for foreman service verbs (ask, wait, answer, card-reply, epic, dispatch, progress, report, review, changes, commit, attach, detach, session, coordinator) finds none used as commands.
- [ ] No skill references a deleted script.
- [ ] The skills check script and the house-guard test pass.
- [ ] `systemctl --user is-enabled foreman-web foreman-worker foreman-tmux` still prints `disabled` three times.

## Notes
- 2026-12-13 user: 2026-12-12 from the sk-fol.2 build: preview-cleanup.py --list-stale still calls foreman show --overlay (a board read). Remove that read when the old scripts are cleaned up, or file it separately.
