---
id: sk-d3m
title: "One command starts a repo's coordinator, and the skills say what each docket wake-up line means"
type: feature
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Owner's real try done (step sk-s-hold-sk-d3m-…, 2026-12-14): 'coordinator-start --focus .' in dotfiles, which had no labelled coordinator, started terminal t16s named dotfiles with role=coordinator in the main checkout; with no further input it oriented, read its Go queue and is handling build reports (dot-9tp, dot-6el.*). One live coordinator terminal in that checkout. Script tests cover the already-running case; wake-up line text was tested with fresh sessions in pull requests 31 and 34."
stage: "Waiting on owner: try a real launch"
---

## Context
From the docket coordinator (t1), after the owner's questions on 2026-12-13: 'what is the correct way to launch a new coordinator?' and 'I'm not going to manually edit a toml file every time'. He opened a new agent session in a repo whose coordinator had ended; docket still named the dead address, so five go marks reached nobody and the new session sat at an empty prompt.

docket's side is docket-dnc.40: docket finds a repo's coordinator from live Herdr terminals (label role=coordinator, or the single unlabelled agent session in the main checkout), sends it one catch-up '[docket] ready: <ids>' line, and shows in the window when nobody is reachable. No config edit.

## What to build
1. One command (or skill step) that starts a coordinator for a repo: a Herdr terminal in the repo's main checkout, named after the repo, labelled role=coordinator, with the agent started on an opening instruction to run orient and then act on the go queue. It refuses or reuses when a live coordinator for that repo already exists.
2. The skills (dispatch 'Wake-ups', read by orient) state what a coordinator does on each line docket sends, so a fresh session needs no handoff note:
   - '[docket] ready: <ids>' (one or several ids)
   - '[docket question <id>] answered ...' and 'reopened'
   - '[docket] <repo> #<n> merged'
   Today dispatch covers the first and third in one paragraph; the question lines and the multi-id form are not described.

## Open points for the spec
- Where the command lives: a script in the dispatch skill, an hc template (none exist today: 'hc templates' is empty), or a docket verb that calls Herdr. House rule: glue between Herdr and docket lives in the skills.
- Which agent and model a coordinator starts with, and whether the owner picks per repo.
- What happens to a standing handoff (handoffs/<coordinator>.md) when a coordinator is replaced.

## Acceptance
- [ ] The owner runs one command in a repo with no coordinator and gets a labelled, named coordinator terminal that orients and reports without further input
- [ ] With go marks already set before launch, the new coordinator picks them up (docket-dnc.40's catch-up line, or its own first read of the go queue)
- [ ] Running the command again while that coordinator is live starts no second one
- [ ] A fresh agent given only the skills and each of the three line kinds reads state and acts correctly (tested with fresh sessions, not asserted)
- [ ] scripts/check.py passes within the always-on budget

## Notes
- 2026-12-13 user: Owner accepted the six defaults in question sk-q-22acb866e8ad6ad0 (2026-12-13); they replace the open points for the spec.
- 2026-12-13 user: Merged in pull request 31 (e1b5fc4). Open: the owner tries a real launch (skills/dispatch/scripts/coordinator-start --focus . in a docket repo with no coordinator); the ~/.local/bin link awaits his yes; no fresh-agent run of the wake-up table yet.
- 2026-12-13 user: Status reset to open by the coordinator: the build is merged and its terminal removed; nothing is left to build. Stage set to show it waits on the owner's try.
- 2026-12-13 user: Contract for docket's Start coordinator button (asked by the docket coordinator 2026-12-13). Command: skills/dispatch/scripts/coordinator-start [--focus] [repo-path] (absolute path in this checkout until the owner approves the ~/.local/bin link). Resolves any path inside the repo to its main checkout; starts 'claude' there with hc run --bg --outlive-parent --name <repo folder> --label role=coordinator --label herdr.space=<repo folder>, cwd = main checkout. Prints '<repo>: started at <address>' or '<repo>: already running at <address>' on stdout. Exit 0 for both started and already running (it reuses and focuses; it does not refuse). Exit 1 with 'coordinator-start: <reason>' on stderr when Herdr cannot be read, the path is not a git repo or the launch fails; nothing is started then. If the window app is unavailable it still starts, prints a notice on stderr and exits 0. Known gaps: (1) 'already running' means a live terminal labelled role=coordinator whose cwd is the main checkout; a coordinator started by hand without that label is not seen, so a second one would start; (2) not yet run from a non-terminal parent process; (3) no real Claude Code launch tried yet (owner's try pending).
- 2026-12-13 user: Owner accepted the link (sk-q-c30440bdd5ea8783): ~/.local/bin/coordinator-start now points at skills/dispatch/scripts/coordinator-start; 'coordinator-start --help' runs from PATH. Still open: the owner's first real launch.
