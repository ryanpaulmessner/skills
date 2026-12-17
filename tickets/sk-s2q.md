---
id: sk-s2q
title: "A coordinator that ends by hang-up is noticed, and starting one for that repo offers to resume its last session"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 58. Real resume, by the owner (step sk-s-72f9cbd75e37e989, 2026-12-14): the GW2 coordinator came back as t1cb with argv 'claude --resume f88d7438-…', the same name, role, space and a session label; its screen shows a recap of the earlier conversation, the reconnect prompt, and it re-reading state on its own with no input. Cause from the probe: closing the coordinator's pane or its space ends it with exit 129."
---

## Incident
2026-12-14, from the docket coordinator (t1): two coordinators ended while the owner still needed them: we_go_next_dev t17q and gw2 t1bh (started that day from the docket window through coordinator-start). Read from hc: both 'finished', exit 129, reason 'killed', die_with_parent false, and they ended 14 seconds apart (finished_ms 1797220336406 and 1797220321978). An earlier dotfiles coordinator vanished the same way. Docket then falls back to the global coordinator, which receives their approvals. Whether the owner closed the panes himself is not known (t1 is asking him). t1bh printed a resume line (claude --resume <session id>); Herdr's guide says a terminal ended by SIGHUP or SIGTERM keeps its program's resume command.

## Build
- Cause first: reproduce in a scratch space what ends a coordinator started by coordinator-start with exit 129 (closing its pane, closing its space, the launching shell's pane closing, the window's Start path). Report which actions do it before changing anything.
- coordinator-start: when the repo has no live coordinator but its last coordinator terminal ended by hang-up and a resume command is known, say so and resume that session instead of starting a fresh one; a flag (--fresh) starts new. Decide the default with the owner if the probe shows resume is unreliable.
- Noticing: a way for the owner to see that a coordinator ended unexpectedly (at least: coordinator-start and orient report 'last coordinator for <repo> ended by hang-up at <time>; resume available'). Anything in the docket window is docket's; hand it to its coordinator.

## Acceptance
- [ ] Probe written up: which actions end a coordinator, with hc records
- [ ] Tests with fake hc: resume chosen when available, fresh with --fresh, fresh when no resume command
- [ ] Real check in a scratch space with a harmless resumable program, or by the owner on a real repo
