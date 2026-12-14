# Brief: sk-9ro.5 — Register GW2 and We Go Next with devserve

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-apps on feat/sk-9ro.5-register-apps. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (the ticket files are not in your worktree yet). Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-9ro.5 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-9ro.5/report.md, not inside this worktree. Then run `hc send t75 "[sk-9ro.5 report] /home/rpmessner/dev/utils/skills/builds/sk-9ro.5/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.
- Second worktree, also yours alone: you may create /home/rpmessner/dev/games/wow-addons/we_go_next_dev/../wgn-devserve with `git -C /home/rpmessner/dev/games/wow-addons/we_go_next_dev worktree add --no-track -b feat/sk-9ro.5-devserve ../wgn-devserve main` and commit there. Same rules: never push. Do not touch that repo's main checkout (it has uncommitted changes and other agents' worktrees) or any other worktree.

## Goal
A We Go Next worktree runs as a devserve preview on this machine (`devserve up` prints a URL, the page loads, `devserve down --drop-db` leaves nothing), the entry that makes it so is ready for the dotfiles coordinator to land, and the devserve skill carries a short recipe so the next Phoenix app is one entry and one config change. GW2 is prepared as far as its repo allows.

## Read first
- /home/rpmessner/dev/utils/skills-apps/AGENTS.md, skills/devserve/SKILL.md, skills/devserve/scripts/devserve (config loading, `DEVSERVE_CONFIG_DIR`, the PORT / DATABASE_URL / PREVIEW contract), docs/specs/devserve.md (decisions 2, 4, 6, 8a)
- `docket show sk-9ro.5` and `docket show sk-9ro.3` in /home/rpmessner/dev/utils/skills
- /home/rpmessner/dev/games/wow-addons/we_go_next_dev/AGENTS.md and /home/rpmessner/dev/games/wow-addons/we_go_next_dev/we_go_next/CLAUDE.md before any edit there; follow that repo's rules (medallion layers, mix aliases, zero warnings)
- ~/dev/AGENTS.md, Elixir house rules

## Tickets
sk-9ro.5. Start with `docket update sk-9ro.5 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at none for configuration; a test in the devserve suite if you change the devserve script.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c4a3504ad5ee763de9e9b6d0c1444c62c8b74141: Standards then Spec (the ticket above), plus Risk for persistence, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner, 2026-12-13: register GW2, We Go Next and any Phoenix app with devserve.
- The real file is ~/.config/devserve/apps.toml and is kept in the dotfiles repo, which another coordinator owns. Do NOT create or edit anything under ~/.config or ~/dev/dotfiles. Develop against a scratch config with `DEVSERVE_CONFIG_DIR=<a directory you create under /tmp>`; deliver the final file as /home/rpmessner/dev/utils/skills/builds/sk-9ro.5/apps.toml for the coordinator to hand over.
- Postgres on this machine: the login role rpmessner exists with createdb (peer auth on the socket); a superuser postgres with password postgres answers on localhost over TCP. No secret goes into apps.toml; if an app needs an env_file, name the untracked path and say what it must hold, without printing values.
- GW2 (~/dev/games/gw2) has a git repo with NO commits, so no worktree can be made from it. Do not commit, init or edit there. Read its config, write its proposed apps.toml entry and the exact dev-config change it needs into the report, and mark it not verified.
- We Go Next facts found by the coordinator (verify them): app at /home/rpmessner/dev/games/wow-addons/we_go_next_dev/we_go_next; config/dev.exs pins `port: 4000`; config/runtime.exs reads DATABASE_URL and PORT but check which Mix environments those branches apply to.
- Previews must not write outside themselves (spec 8a): devserve sets PREVIEW=1. Find what We Go Next writes externally in dev (API calls, file ingestion from the WoW client folder, LLM calls) and state for each whether a preview can trigger it. If one can, ask before designing a guard.

## Scope and boundaries
- Allowed in the skills worktree: skills/devserve/ (the recipe in SKILL.md or a reference file it points to; script changes only if registration exposes a real defect, with a test).
- Allowed in the wgn-devserve worktree: the smallest dev-config change that makes the app honour PORT and DATABASE_URL in dev, nothing else. Use that repo's own database naming for anything you create by hand; devserve creates and drops preview databases itself.
- Choose port ranges that do not overlap each other or ports these apps already use (4000 to 4002); give each app a range of 10.
- Data mode: prefer `fresh` (create, migrate, seed) unless a dev database for the app already exists on this machine to copy; say which you chose and why.
- A sibling build, skills-tmux (sk-9ro.6), is fixing the devserve tmux backend in another worktree and may edit skills/devserve/scripts/devserve. Use the systemd backend (the default here). Conflicts are resolved at close-out.
- Never start the apps' main servers, never touch the WoW client folder, never run a deploy.

## Browser checks
We Go Next becomes a registered app in your scratch configuration: run `FOREMAN_SESSION=skills-apps DEVSERVE_CONFIG_DIR=<scratch> devserve up` from the wgn-devserve worktree, confirm `devserve ls --json` shows that worktree and owner, load the page (curl for status and title is enough; a screenshot if a browser tool is available) and report unit, URL, database and what loaded. Then `devserve down <unit> --drop-db` and show that no unit and no preview database remain. Report a startup failure with its log; do not improvise a hand-run server.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- In the wgn-devserve worktree, `devserve up` prints a URL in the app's range and the page loads with a 200; `devserve down --drop-db` leaves no unit and no database (outputs in the report).
- `devserve ls` with the scratch configuration lists both app entries; a deliberately overlapping range is refused (output in the report).
- /home/rpmessner/dev/utils/skills/builds/sk-9ro.5/apps.toml holds the final entries for both apps, with no secrets.
- The recipe exists in the devserve skill, and you followed it literally once (from a clean scratch config) to re-add We Go Next; note every step where the recipe was wrong or missing and fix the recipe.
- We Go Next gate for your change: its `mix precommit` if present, else `mix compile --warnings-as-errors` and `mix test` for anything you touched; state what you ran and the result. If the suite needs services you do not have, say so.
- Skills gates: `python3 -m unittest discover -s skills/devserve/scripts`, `python3 scripts/check.py`, and `docket check` in /home/rpmessner/dev/utils/skills.
- The report lists, for GW2, the proposed entry, the needed config change and what blocks verification.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
