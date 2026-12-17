---
id: sk-9ro.5
title: "Register GW2 and We Go Next with devserve"
type: task
status: closed
priority: 1
parent: sk-9ro
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Owner tried the real We Go Next preview at http://127.0.0.1:4120 and accepted (sk-q-e3dbccc49418532d). Proven: devserve up from a We Go Next worktree with the installed, dotfiles-linked configuration; four pages HTTP 200; teardown left 0 units and 0 preview databases; loader accepts both entries and refuses overlapping ranges (pull requests 22 and 24). Not met, moved to sk-9ro.7: GW2 registration (its repo has no commits) and the recipe followed by a non-author."
---

## Context
Owner, 2026-12-13 (question sk-q-832a63fbb1717f2a): 'gw2 and we go next and any pheonix elixir app'. devserve spec decisions 2, 6 and 8a (docs/specs/devserve.md).

## What to build
- `~/.config/devserve/apps.toml`, kept in dotfiles, with entries for GW2 (`~/dev/games/gw2`) and We Go Next (`~/dev/games/wow-addons/we_go_next_dev/we_go_next`): non-overlapping port ranges, start command, data mode, migrate and seed commands. No secrets in the file.
- Each app's dev config honours PORT and DATABASE_URL. GW2 reads PORT in runtime.exs already; DATABASE_URL is read only in prod.
- Each app checked for external writes under PREVIEW=1 (GW2 calls the GW2 API; We Go Next ingests combat logs): a preview must not write outside itself.
- A short 'add a Phoenix app' recipe in the devserve skill, so the next app is one entry and one config line.

Found: GW2's repo has no commits yet, so it has no main checkout to make a worktree from; that must be settled with the owner before GW2 can be previewed. The dotfiles edit goes through the dotfiles coordinator (t1).

## Acceptance
- [ ] In a worktree of each registered app, `devserve up` prints a URL in that app's range and the page loads; `devserve down --drop-db` leaves no unit and no database
- [ ] devserve's config loader accepts both app entries; overlapping ranges are refused (`devserve ls` lists previews and main units, not configured apps)
- [ ] The recipe was followed once by someone who did not write it (a build session) to add the second app

## Notes
- 2026-12-13 user: Owner (sk-q-31e65f5d4be9f933): We Go Next's Ask may call Anthropic or Codex in a preview because it needs a click; the rule is that a preview never makes outside calls without a click. No guard. Forwarded to build t8t.
- 2026-12-13 user: Build t8t: We Go Next preview verified twice (200, clean teardown). We Go Next's mix test has 2 failures that reproduce unchanged at its main 506059a (analysis_entry_test.exs:93, analysis_test.exs:51: #analysis-dock / #follow-up-context expected gone); not caused by this work, to be raised with the owner for that repo.
- 2026-12-13 user: Skills part merged in pull request 22 (265bdae). Owner chose (sk-q-c5ef08f8e0260d98) that the coordinator activates: We Go Next local main fast-forwarded to 3c15d33 (not pushed; that repo is now 59 ahead of its remote); ~/.local/share/devserve/pg.env created, mode 600; the we_go_next entry handed to the dotfiles coordinator (t1). Open: real 'devserve up' check once apps.toml is linked; GW2 (no commits); recipe followed by a non-author.
- 2026-12-13 user: 2026-12-13: dotfiles linked ~/.config/devserve (dot-7zo.18, dotfiles pull request 35). Real preview from the installed setup, owner try-it-sk-9ro.5, worktree wgn-devserve: devserve up printed http://127.0.0.1:4120; / /analysis /failures /settings all 200; left running for the owner to try.
