---
id: sk-nda.18
title: "coordinator-start --expect: accept the global fallback coordinator for a repo that has none of its own"
type: task
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "Merged in pull request 56. Real check by the owner (step sk-s-b74caad17cef0544, 2026-12-14): clicking the coordinator button for the docket repo, whose coordinator is the global one (docket coordinator --json: global -> t1), focuses the running coordinator. Refusals were checked for real with the installed command."
---

## Incident
2026-12-14, docket coordinator (t1), after sk-nda.17 merged: when a repo has no coordinator of its own, docket's control (docket-dnc.37.20) calls 'coordinator-start --focus --expect <global address> <selected repo>' (for example t1 with the gw2 path). sk-nda.17 requires ADDRESS to be labelled role=coordinator with cwd equal to REPO's main checkout, so that call is refused: t1 has no role label and its cwd is the home folder.

## Build
- --expect verifies the terminal is live and is a coordinator, then focuses it; it no longer requires that its cwd is REPO's main checkout. REPO is used for the printed name only.
- What marks the global coordinator is not settled: either it carries the label role=coordinator like the others, or the launcher reads a configured address. Ask the docket coordinator (through the skills coordinator) which docket intends before building; never read or edit the owner's config without that answer.
- Success stdout stays '<repo>: focused ADDRESS' (docket accepts that or '<repo>: already running at ADDRESS').
- A terminal that is not a coordinator at all is still refused: one stderr line, non-zero, nothing started.

## Acceptance
- [ ] Tests, failing first: a coordinator whose cwd is another folder is focused for REPO; a non-coordinator terminal is refused; gone/finished refused; no hc run in any case
- [ ] Real check with the global coordinator's address and the gw2 path
- [ ] Docket coordinator told when installed

## Notes
- 2026-12-13 user: Settled with the docket coordinator (t1), 2026-12-14: docket is the authority. 'docket coordinator --json' maps each configured repo's main checkout to {source: label|agent|global, address}. Rule to build: --expect ADDRESS REPO is accepted iff that map gives ADDRESS for REPO (any source) and the terminal is live; when docket is unavailable or REPO is not in the map, fall back to sk-nda.17's rule (role=coordinator and cwd = REPO). Any other repo's coordinator is still refused. Seen today: gw2 -> global t1; form-engine -> agent t8r (an unlabelled agent in the main checkout), which sk-nda.17's rule also refuses.
- 2026-12-13 user: Final rule, agreed with t1: ADDRESS is accepted when the terminal is live AND (it carries role=coordinator with cwd = REPO main checkout, as sk-nda.17, OR ADDRESS equals the address 'docket coordinator --json' reports for REPO; sources are label, agent, config, global). Anything else refused as now. If docket is missing or REPO is not in its output, only the first branch applies. The global coordinator is a configured address in the owner's config and deliberately carries no role label; the launcher reads it only through that docket command, never the config file.
- 2026-12-13 user: 2026-12-14: the owner's step (sk-s-85b75f8e0ecba76c) exercised the docket control's Start on gw2 (new coordinator t1bh), not the global focus case. No real positive '--focus --expect <global address> <repo>' run exists yet: docket's tests used a stand-in launcher. The one real case left is the docket repo (still global -> t1): the docket coordinator is asking the owner to click 'Coordinator: t1 (global)' there and will send the status line. Close on that.
