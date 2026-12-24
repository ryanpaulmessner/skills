# Brief: sk-s7s

## This build
- Ticket: sk-s7s
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/s7s-no-gh-creds on feat/sk-s7s-no-gh-creds
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): s7s-no-gh-creds
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-s7s/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Build sessions start with no GitHub credentials. "Builds never push" then holds because they can't, not only because a hook refuses. Coordinators keep pushing and opening PRs as today.


## Read first
- `docket show sk-s7s` in the main checkout.
- `skills/dispatch/scripts/launch.py`: how a build's `hc run` argv and environment are built (the `env DEVSERVE_OWNER=…` prefix), for pi and agy builds, and `launch.py worker` if it has merged.
- How this machine authenticates to GitHub (probed by the coordinator, 2026-12-19):
  - origin remotes use SSH (`git@github.com:…`)
  - HTTPS uses `gh auth git-credential` as git's credential helper
  - gh reads its config dir
  - no `GH_TOKEN` or `SSH_AUTH_SOCK` in the coordinator's environment, so SSH probably uses keys from `~/.ssh` config

  Probe before deciding: house rule 9.
- The house guard hooks that refuse build pushes (`~/.claude/hooks/`, pi house-guard): kept as the second line, unchanged.


## Tickets
sk-s7s

## Skills
`tdd`. Seams:
- A `launch.py` test checks the build's argv and environment. GitHub tokens are unset (`GH_TOKEN`, `GITHUB_TOKEN`, `GH_ENTERPRISE_TOKEN`). `GH_CONFIG_DIR` points at an empty per-build directory. SSH to GitHub can't use the user's keys or agent, for example `GIT_SSH_COMMAND` with no agent, no config identities and `IdentitiesOnly=yes`. `GIT_TERMINAL_PROMPT=0`.
- A live probe in a scratch build terminal, started the way a build starts:
  - `gh auth status` reports not logged in
  - `git push` to a scratch remote on GitHub fails for lack of credentials. Use `--dry-run`, or a push to a branch that doesn't exist on a repo you'd never push to; don't create anything.
  - `git commit` and the gate still work
  - from the same worktree, the coordinator's own shell can still push. Use `git push --dry-run`.

  Paste the outputs.


## Decisions already made
- Fetching stays as today: builds read origin through the local main checkout.
- Anything a build reads from GitHub today (for example PR JSON) moves to the coordinator. List each one you find in the report. Don't add a credentialed path.
- Never put a secret file's path or value in a tracked file. Don't touch `~/.ssh`, and don't name key files.


## Scope and boundaries
Allowed: `launch.py` (the build environment), its tests, one line in `launch.md` and the builder worker file if a build instruction mentions GitHub access.

Off limits:
- the hooks (dotfiles), coordinator environments, `~/.ssh` and gh's real config
- `launch.py worker` (sk-xr6.16, in review), unless it has merged: then give runner workers the same environment, except `follow-up` if it needs docket only.

Running siblings, expect merges in `launch.py`:
- sk-0kq.8, sk-rjs, sk-xr6.17
- sk-sj4 (PR 249)


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests and the live probe above pass.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-s7s --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/s7s-no-gh-creds. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
