---
id: sk-9ro.3
title: "Build sessions use devserve for browser checks"
type: task
status: closed
priority: 2
parent: sk-9ro
blocked_by: ["sk-9ro.1","sk-9ro.2","sk-9ro.5"]
related: []
supersedes: []
discovered_from: null
labels: ["initiative"]
created: 2026-10-18
closed: 2026-12-13
close_reason: "Brief template and close-out use devserve (merged earlier; check.py green). Real dispatch: the wgn-devserve build ran its browser check on a devserve preview (port 4120, owner try-it-sk-9ro.3); We Go Next pull request 15 merged 2026-12-14; close-out left no preview (devserve ls empty) and no we_go_next_preview database (count 0); terminal t14h, the worktree and the branch are removed."
---

## What to build
Wire devserve into the dispatch workflow so build sessions stop improvising ports, acceptance databases and servers. Spec Decision 8, acceptance check 6.

## Interfaces
Consumes: devserve CLI (ticket 1); a configured app (ticket 2).


## Acceptance
- [ ] dispatch brief template: 'run devserve up for browser checks' replaces 'use another port and your own databases'; the preview's owner is the session name
- [ ] dispatch close-out: devserve down --drop-db for the session's previews before killing the window
- [ ] The next real dispatch runs its browser check on a devserve preview and close-out leaves no preview or database (check 6)
- [ ] check.py green

## Notes
Merged adbeffa: brief template and close-out cleanup. Open: check 6 on the next real dispatch of a registered app (foreman).
- 2026-12-13 user: Status reset from in_progress to open by the skills coordinator: no terminal carried ticket=sk-9ro.3 and nothing had touched it since 2026-10-18. Code merged in adbeffa; open: check 6. Foreman is parked, so the 'next real dispatch' must be arranged, not awaited.
- 2026-12-13 user: Owner answer (sk-q-832a63fbb1717f2a): register GW2, We Go Next and any Phoenix app with devserve. Found on this machine: no ~/.config/devserve/apps.toml; ~/dev/games/gw2 has no commits and no tracker (it reads PORT in runtime.exs; DATABASE_URL only in prod); we_go_next is at ~/dev/games/wow-addons/we_go_next_dev/we_go_next; psql fails with 'role rpmessner does not exist', so local Postgres is not set up for this user. Check 6 needs those fixed first.
- 2026-12-13 user: Check 6 now waits on sk-9ro.4 (Postgres role) and sk-9ro.5 (apps registered). After those: dispatch one small real ticket in a registered app with the browser-check slot filled; record URL, owner, browser result, and that close-out left no preview or database.
- 2026-12-13 user: sk-9ro.5 closed 2026-12-13 (owner tried the real preview). One line left: a real dispatched build with a devserve browser check; choice of build is with the owner (sk-q-07b74d35a702861a).
- 2026-12-13 user: Build reported 2026-12-13 (We Go Next we-e1m, commit f9d811b): browser check ran on a devserve preview (owner try-it-sk-9ro.3, port 4120), ten screenshots in builds/sk-9ro.3/evidence. Coordinator reran the two feature tests: 4 tests, 0 failures. Left: publication choice with the owner, then close-out must leave no preview or database.
- 2026-12-13 user: Owner pushed We Go Next main (sk-q-c396bb78bc3ff989). Branch pushed and pull request opened in rpmessner/we_go_next_dev; that repo is outside docket's config, so its approval comes in chat. Preview kept running until then.
- 2026-12-13 user: We Go Next now has its own coordinator (t17q, 2026-12-14). Agreed: this session keeps the merge and cleanup of its pull request 15, worktree wgn-devserve, preview on 4120 and terminal t14h; tell t17q when it merges so it can recheck its queue and we-e1m.
- 2026-12-13 user: We Go Next coordinator (t17q), 2026-12-14: pull request 15's failing Quality check is not from this change; main has failed CI since the Codex adapter landed (7 tests need the codex CLI). Fix is their pull request 17 (we-wc8). After it merges: merge main into fix/we-e1m-analysis-dock-tests, confirm the check is green, then the owner's approval. t17q will say when 17 lands.
