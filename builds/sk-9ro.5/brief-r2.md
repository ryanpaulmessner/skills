# Brief (round 2): sk-9ro.5 — devserve expands the home directory in `path` and `env_file`

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-apps on feat/sk-9ro.5-register-apps. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (the ticket files are not in your worktree yet). Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-9ro.5 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-9ro.5/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-9ro.5 report] /home/rpmessner/dev/utils/skills/builds/sk-9ro.5/report-r2.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.
- Second worktree, also yours alone: you may create /home/rpmessner/dev/games/wow-addons/we_go_next_dev/../wgn-devserve with `git -C /home/rpmessner/dev/games/wow-addons/we_go_next_dev worktree add --no-track -b feat/sk-9ro.5-devserve ../wgn-devserve main` and commit there. Same rules: never push. Do not touch that repo's main checkout (it has uncommitted changes and other agents' worktrees) or any other worktree.


## Goal
An apps.toml entry can be written without the login name or a machine path: `path = "~/dev/..."` and `env_file = "~/.local/share/devserve/pg.env"` work exactly as their absolute forms do today. The dotfiles repo is public and may not track a user name or machine path, so the We Go Next entry cannot be added until this exists (dotfiles ticket dot-7zo.18).

## Read first
- Round 1 brief and report: /home/rpmessner/dev/utils/skills/builds/sk-9ro.5/brief.md, report.md. Round 1 is merged (pull request 22); main is at 265bdae or later.
- skills/devserve/scripts/devserve: `load_config` (the loop over 'path' and 'env_file' near line 67), every later use of `config['path']` and `config['env_file']` (systemd EnvironmentFile, tmux read_env, common_dir matching), and what `ls --json` prints.
- skills/devserve/configuration.md.

## Tickets
sk-9ro.5 (already in_progress). Report discovered work rather than creating tickets.

## Skills
- `tdd`: a failing unit test first, in the existing non-integration devserve test files, through `load_config` or the CLI as those tests already do.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against the new base (main after you merge it): Standards, Spec, and Risk (shared config). Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- First run `git merge --ff-only main` in /home/rpmessner/dev/utils/skills-apps so the branch starts from merged main. The commit hook no longer needs ticket files carried into the branch; carry none.
- Expand a leading `~` (and `~/`), and a leading `$HOME`, in `path` and `env_file` only, once, at config load, so everything downstream sees absolute paths. No other variables, no `~user`, no expansion in `start`, `migrate`, `seed` or `env`.
- Validation that these fields are absolute applies after expansion. A relative path that is not home-anchored is still refused.
- Absolute paths keep working unchanged.

## Scope and boundaries
- Allowed: skills/devserve/scripts/devserve, its unit tests, skills/devserve/configuration.md (the field descriptions, the example and the recipe: show the `~` form), and builds/sk-9ro.5/apps.toml (rewrite both stanzas to the `~` form).
- Do not edit ~/.config, ~/dev/dotfiles, the We Go Next repo or ~/.local/share/devserve/pg.env (it exists now, mode 600).
- No other build is running in this repo.

## Browser checks
Re-prove the real thing with the `~` form: a scratch `DEVSERVE_CONFIG_DIR` holding the We Go Next stanza written with `~` for both fields and `env_file = "~/.local/share/devserve/pg.env"`, then from a We Go Next worktree (your wgn-devserve worktree is fine; its branch is now that repo's main) run `FOREMAN_SESSION=skills-apps devserve up`, confirm the 200, the owner and worktree in `devserve ls --json`, then `devserve down <unit> --drop-db` and show nothing remains. Do not click Ask.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- A unit test fails before the change and passes after: a config with `~/...` in both fields loads to the same absolute values as the absolute form; `$HOME/...` likewise; a non-anchored relative path is refused.
- The live We Go Next preview cycle above succeeds with the `~` stanza (outputs in the report).
- `python3 -m unittest discover -s skills/devserve/scripts`, `DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts` (expect 44 or more, OK), `python3 scripts/check.py`, and `docket check` in /home/rpmessner/dev/utils/skills pass.
- builds/sk-9ro.5/apps.toml in your worktree contains no login name and no absolute home path (`grep -c rpmessner` prints 0).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Then send the report path as specified above.
