# Brief: sk-cez

## This build
- Ticket: sk-cez
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/cez-home-paths on fix/sk-cez-home-paths
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): cez-home-paths
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-cez/report-r3.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Build records (`brief.md`, `loop.md`, the report path lines) never hold the home folder's absolute path. Dispatch writes `~/…` and expands it wherever it uses a path, so `python3 scripts/check.py` passes in the main checkout without hand edits.


## This round
Merge round, no review findings. Pull request 256 was approved by the owner at head c475028 but conflicts with main, so it cannot merge. Bring the branch up to date with local main (db165e1 or later) and make the suite pass on the merged head.

- `git merge main` in the worktree conflicts in three files: `skills/dispatch/scripts/launch.py`, `test_go_state.py` and `test_launch.py` (four blocks).
- `launch.py`: keep this branch's `shell_path` and `brief_paths`; take main's `prepare(args, project, *, after_pick_granted=False)` signature.
- `test_go_state.py`: `run_script` takes both sides' keyword arguments (`home_paths` from this branch; `capacity`, `read_grants`, `report_time` from main). The loop line keeps this branch's `{path}` report path and main's `report` / `os.utime` lines.
- `test_launch.py`: main now requires build names of the form `<ticket id>-<slug>`, so fixtures there use `demo-1-build`. This branch's home-relative assertions that say `demo-build` (for example `- Worktree: ~/src/demo-build`, `~/demo-build`) will not conflict textually but must follow the new name. Fix them from the failing tests, not by loosening the assertions.
- Main also added `prepare --from`, kept `Runner:` lines in `prepare`, and new callers that write paths into `loop.md` and briefs (sk-xr6.52, sk-xr6.53, sk-xr6.46). Check each new write of a worktree, repo or report path on main against this ticket's rule (home-relative in records) and say in the report which you changed and which already comply.
- Do not change behaviour beyond what the merge needs. Report anything on main that contradicts this ticket's approach instead of reworking it.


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
- The merge is committed, the worktree is clean, and these gates pass on the merged head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- Run the gates once on the merged head and report; do not chase later tip moves.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-cez --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/cez-home-paths. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
