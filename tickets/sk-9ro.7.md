---
id: sk-9ro.7
title: "devserve: register GW2 once it has a first commit, by following the recipe"
type: task
status: closed
priority: 3
parent: sk-9ro
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "GW2 pull request 1 merged (owner accept gw2-q-b8b33c58b887e845; mix precommit 54 tests, 0 failures). From the installed apps.toml, in the GW2 worktree: 'devserve up' printed http://127.0.0.1:4130 and the dashboard page returned 200; 'devserve down --drop-db <unit>' left no gw2 unit and no gw2_preview database. Recipe fixes merged in skills pull request 38; entry installed by dotfiles. GW2 onboarded to docket (pull request 2). Worktrees and branches removed."
---

## Context
Split from sk-9ro.5 at its close (2026-12-13). We Go Next is registered and proven. GW2 could not be: its repo has no commits, so it has no worktree to preview from. A proposed GW2 stanza (ports 4130-4139) is in builds/sk-9ro.5/apps.toml. This also carries sk-9ro.5's unmet line: the 'Add a Phoenix app' recipe in skills/devserve/configuration.md has only been followed by the build that wrote it.

Waits on the owner making GW2's first commit (his repo, his call).

## Acceptance
- [ ] A session that did not write the recipe follows it to register GW2; what it had to guess is fixed in the recipe
- [ ] In a GW2 worktree, devserve up prints a URL in 4130-4139 and the page loads; devserve down --drop-db leaves no unit and no database
- [ ] The entry is in the dotfiles-managed apps.toml (handed to its coordinator)

## Notes
- 2026-12-13 user: Owner set Go 2026-12-13. GW2 state: no commits on main, 12 untracked top-level entries, no remote; runtime.exs reads PORT (default 4002) and reads DATABASE_URL only in prod. First commit is the owner's call: sk-q question filed. Then one build: follow the recipe, add DATABASE_URL/PREVIEW handling in dev on a GW2 branch, prove up/down.
- 2026-12-13 user: Owner chose (sk-q-21db2a86d18c75d4) that the coordinator makes GW2's first commit. Done: checked 113 files (1.6 MB) for secrets and local paths: only Phoenix's generated dev/test secret_key_base and the postgres dev password, .mcp.json reads its key from the environment; committed as 08f3f2c 'Initial commit' on local main; nothing pushed, no remote.
- 2026-12-13 user: Owner gave GW2's remote 2026-12-13: git@github.com:rpmessner/GW2AccountInfo.git. Added as origin in ~/dev/games/gw2; fetch shows it is empty (private, no branches). Main must be pushed once by the owner before the build's GW2 branch can become a pull request; agents never push main.
- 2026-12-13 user: Owner pushed GW2 main 2026-12-13: origin/main is at 08f3f2c and local main tracks it. The build's GW2 branch can now become a pull request.
- 2026-12-13 user: Build reported. Published: skills pull request 38 (recipe fixes, staged entry) and GW2 pull request 1 (rpmessner/GW2AccountInfo: dev honours DATABASE_URL, PREVIEW=1 turns off Oban plugins). Entry handed to the dotfiles coordinator. GW2 preview left running on 4131 under owner try-it-sk-9ro.7 with a temporary config folder (/tmp/tmp.3w3JQQLCOL). Follow-up seen, not filed (GW2 has no tracker): Oban compile warning on cold builds and package advisories from mix deps.get.
- 2026-12-13 user: Skills side merged in pull request 38; build terminal and skills worktree removed. Open until GW2 pull request 1 merges and dotfiles installs the entry; then one real 'devserve up' from the installed config closes it. GW2 worktree ~/dev/games/gw2-devserve and its preview (4131, owner try-it-sk-9ro.7) are kept for the owner's try.
- 2026-12-13 user: Dotfiles: entry is dot-w6t, dotfiles pull request 46 (byte-identical stanza), live after the owner approves and the dotfiles coordinator syncs. GW2 pull request 1 is not on the Pull requests screen (GW2 is not in docket's config): approval asked as a confirm question on this ticket.
- 2026-12-13 user: Dotfiles dot-w6t merged and synced 2026-12-13: the gw2 entry is in the live ~/.config/devserve/apps.toml and the loader accepts it. Left: GW2 pull request 1 (owner's answer on sk-q-65fc62b6f27275c2), then one real devserve up from the installed config.
- 2026-12-13 user: Owner approved onboarding GW2 to docket (sk-q-f8745cfac222f373). Done 2026-12-14 in ~/dev/games/gw2: docket init --prefix gw2, docket check valid, docket repo request -> Requested. docket.toml published as GW2 pull request 2 (branch chore/gw2-docket-onboarding, worktree ~/dev/games/gw2-docket); the main checkout holds an identical untracked docket.toml that must be removed before fast-forwarding after the merge. Once the owner adds the repo, pull requests 1 and 2 show on his tab.
