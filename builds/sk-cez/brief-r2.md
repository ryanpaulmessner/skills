# Brief: sk-cez

## This build
- Ticket: sk-cez
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/cez-home-paths on fix/sk-cez-home-paths
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): cez-home-paths
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-cez/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Build records (`brief.md`, `loop.md`, the report path lines) never hold the home folder's absolute path. Dispatch writes `~/…` and expands it wherever it uses a path, so `python3 scripts/check.py` passes in the main checkout without hand edits.


## This round
Your PR conflicts with main. Today's merges (PRs 241–245, 248, 251, 252, 254, 258, 259, 262, 264, 265 and 267) changed the same code. Merge `origin/main` into your branch with `git merge origin/main` in the worktree. The coordinator has already fetched it, so don't fetch.

Resolve every conflict so that both sides' behaviour survives. Each side's intent is in its merged PR on GitHub (`gh pr view <n> --repo rpmessner/skills`) and in `builds/<ticket>/report.md` in the main checkout. Where the two sides genuinely contradict, keep main's behaviour, adapt yours on top of it, and say so in the report. Don't drop a test from either side.

Then:
- Commit the merge as its own commit.
- Rerun every gate in your brief's **Done when**, in order, and record them with `closeout.py gate`.
- Write the round report to the path below. List each conflicted file and how you resolved it.

Running siblings are resolving the same kind of conflict: sk-sj4, sk-0kq.8, sk-rjs, sk-cez, sk-uxy, sk-e7g and sk-tyn. Don't wait for them.

## Read first
- `docket show sk-cez` in the main checkout.
- `scripts/check.py` `home_path_errors`: what it flags.
- `skills/dispatch/scripts/launch.py`: brief fills (`## This build` values) and every `loop.md` field it writes.
- `skills/dispatch/scripts/loop_record.py`: `update`, the fields, and the readers.
- `closeout.py`: readers of loop and brief paths, and the publish and records scrub (keep it).
- `factory/workers/builder/worker.md`: report path and worktree instructions.
- Readers: `rg -n "Worktree|Main checkout|Report|brief" skills/dispatch/scripts/*.py` (excluding tests).


## Tickets
sk-cez

## Skills
`tdd`, with a fake HOME (`HOME=<tmp>`) and worktrees under it.
- A launch writes `brief.md` and `loop.md` with `~/…` paths and no home prefix.
- `loop_record.py update` with an absolute home path stores it as `~/…`.
- Every reader that opens a path from `loop.md` or the brief expands `~`: retire, publish, round, resume, go-state and recovery each work on a `~` record. Old records with absolute paths still work.
- `check.py` passes on a scratch main checkout after a launch.


## Decisions already made
- Store `~/…` only for paths under HOME. Other absolute paths stay as they are.
- Expand with `os.path.expanduser` at the point of use, and only for path fields, never free text.
- Keep the check and the publish and records scrub as backstops.
- The build prompt says the report path in `~` form, and that the builder expands it. pi's tools and the shell both take `~` in a shell path, but check the write tools.


## Scope and boundaries
Allowed: `launch.py`, `loop_record.py`, `closeout.py` (readers only), `go-state.py` and other dispatch readers, the builder worker file's path lines, and tests.

Off limits: `scripts/check.py` rules, and the scrub.

Running siblings, expect merges in `launch.py` and `closeout.py`:
- sk-s7s (build env, closeout gate base)
- sk-zss.3, sk-1fi, sk-rjs, sk-qpu, sk-2vn
- PRs 241 to 252 in review


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-cez --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/cez-home-paths. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
