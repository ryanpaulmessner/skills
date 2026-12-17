---
id: sk-fol
title: "Build sessions run on Herdr: dispatch and orient over hc"
type: epic
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "dispatch and orient rewritten over hc and the old transport removed (sk-fol.1 to .3)."
---

Skills half of the approved Herdr workspace spec. Spec: `~/dev/dotfiles/docs/specs/herdr-workspace.md` (approved 2026-12-12). Design pack: `~/dev/dotfiles/docs/specs/herdr-workspace.design.md`. Dotfiles half: epic dot-7zo in the dotfiles repo.

## Goal

Coordinators launch and follow pi builds through `hc` with no tmux and no foreman service.

## Non-goals

- A board, cards, or any replacement for foreman's approvals beyond chat and the interim questions view.
- Starting, uninstalling or reconfiguring foreman.
- Custom Herdr keys, layouts or mods.
- The ticket tracker (docket).

## Rules a build session keeps (from the spec's state table)

- A build never pushes, opens a PR or merges. Only the coordinator pushes, and only a feature branch.
- A build in "needs coordinator" is raised to Ryan in the coordinator's same turn.
- "Done" from Herdr is not a report. Only a report message with an existing report file is.
- A build's terminal is removed only after close-out or an explicit abandon.
- One build per worktree.
- A failed build is never silently restarted more than the usage-limit rule allows.

## Ask first

- Anything that stops or restarts herdr-core.
- Pushing main or master, or merging a PR Ryan has not approved.
