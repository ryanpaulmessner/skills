---
id: sk-ihy
title: "Owner step with a command but no machine -> retire and ask.py require --machine"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 138 merged: retire and ask.py step refuse a step with --copy or --run and no --machine, before any change. 389 tests pass."
---

## For you
A step that gives you a command to run always says which machine to run it on. On 2026-12-16 my trial-day step (sk-s-a8f52ad5d8714c1e, filed by `closeout.py retire --step … --copy …`) named no machine; you ran it on the Mac, where the command does not exist, and the trial did not start.

check: better API, `skills/dispatch/scripts/closeout.py` (retire) and `ask.py step`
blocks: `retire sk-4wr.8 --keep … --step … --copy "~/dev/utils/skills/skills/dispatch/scripts/coordinator-start --pair ~/dev/utils/skills"` with no `--machine`
passes: the same with `--machine ryanpc`; a step with no `--copy` and no `--run`

Built: no, filed.

## How to check
In a scratch repo, retire with `--step` and `--copy` but no `--machine` is refused before sync with a message naming `--machine`; with it, the step is filed with the machine set.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
