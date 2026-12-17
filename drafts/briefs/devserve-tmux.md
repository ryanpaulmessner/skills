You are a build session in the skills repo (/Users/ryanmessner/dev/foreman-worktrees/devserve-tmux, a worktree of ~/dev/utils/skills on branch feat/devserve-tmux, based on 8136134). A coordinator session dispatched you and will read your output. Work autonomously; ask only when a decision is genuinely the user's.

## Goal
`devserve up/down/ls --json/gc/logs` works on the user's work Mac by replacing the systemd backend with a tmux backend (one backend for Linux and macOS), so coordinators and build sessions can start an isolated ReportSystem server for any worktree (own port, own database) and nobody has to ask the user to start a server. Full behaviour and acceptance: tickets/sk-bso.md in this repo (read all of it).

## Read first
- tickets/sk-bso.md (this ticket), sk-9ro.md and children (the systemd design it replaces).
- skills/devserve/SKILL.md, configuration.md, lifecycle.md, scripts/devserve, scripts/test_devserve.py, scripts/test_integration.py, scripts/render_lifecycle.py.
- ReportSystem facts for the app registration (read-only): /Users/ryanmessner/dev/work/ReportSystem/config/dev.exs, README.md "Running more than one worktree" on branch chore/per-worktree-ports (PR #352: PORT, HTTPS_PORT, TEST_HTTP_PORT; not merged yet), /Users/ryanmessner/dev/work/tools/wt/ (worktree helper that symlinks .env).

## Tickets
sk-bso (files tracker in this repo). The coordinator claimed it and will close it; do not edit ticket files.

## Skills
- `tdd` at these seams: registry state file (write under flock, liveness = tmux window + pane pid + TCP listener), `up` (port pick, DB create/clone, tmux window with the start command, secrets via a launcher reading env_file, never argv/tmux env), `down` / `--drop-db`, `ls --json` shape unchanged, `gc` finding orphan previews and pre-reboot databases from the state file.
- `verify-before-claiming` before writing the report.
- `code-review` on your own diff against 8136134 before printing the marker: Standards and Spec axes (Spec = sk-bso), plus Risk (dropping databases, secrets handling, killing tmux windows). Run the axes one after another; spawn no subagents. Fix every Critical and Important finding, then re-run the tests.

## Decisions already made
- One tmux backend on Linux and macOS (user decision 2026-10-19, in the ticket). Keep the CLI interface and `ls --json` shape.
- Previews run in a `devserve` session on the user's default tmux server (socket configurable), one window per preview, named after it.
- On this Mac only ReportSystem needs registering. Write the ReportSystem entry for `~/.config/devserve/apps.toml` into your report (do not create or edit that file yourself): start command from the worktree (`mix phx.server` with PORT and HTTPS_PORT; note the app only honours PORT once PR #352 is in the branch), DATABASE_URL per preview cloned from the local dev DB as a template, env_file pointing at ReportSystem's .env (0600).
- Python: the script is stdlib-only `#!/usr/bin/env python3`; this Mac has Python 3.9 at /usr/bin/python3 and no newer one. Keep it 3.9-compatible (no tomllib: carry a tiny TOML subset parser or use a JSON registry config if the ticket allows), or say clearly if that is impossible.

## Rules
- Work only in this worktree. Do not touch ~/dev/utils/skills main checkout, ~/dev/foreman, ReportSystem or any worktree under ~/dev/work/fix-branches.
- No commits, pushes, merges. Do not create ~/.config/devserve/apps.toml.
- Tests: use a scratch tmux socket (`tmux -L devserve-test`) and scratch Postgres databases you create and drop (name prefix `devserve_test_`). Never start a real ReportSystem server and never touch the developer's dev database except reading it as a clone template in a test you skip by default.
- No harness dirs (.claude, .pi, ~/.agents).

## Build loop
Use the `foreman` skill's best-effort sender for `foreman progress sk-bso "<milestone; next step>"`.
For a build-time question you cannot answer, run `foreman ask decision sk-bso --question "<question>" --option "<A>" --option "<B>" --recommendation "<A>"` directly, then `foreman wait <returned-request-id> --timeout 7200` in your shell. Resume only with `state: answered`.

## Done when
Every acceptance item in sk-bso.md holds on this Mac (tmux backend, state-file registry, gc, secrets never in argv/tmux env); unit and integration tests pass; SKILL.md/configuration.md/lifecycle.md describe the tmux backend; the report contains the apps.toml entry for ReportSystem and the exact `devserve up` command a build session would run. Evidence as file:line.

## Report back
Write /Users/ryanmessner/dev/utils/skills/drafts/sessions/devserve-tmux.md: what changed (file:line), evidence, review findings per axis, the apps.toml entry, anything open, final test output. Use the `foreman` skill's best-effort sender for `foreman report sk-bso --path /Users/ryanmessner/dev/utils/skills/drafts/sessions/devserve-tmux.md`. Then print DEVSERVE-TMUX DONE alone on the last line.
