# Brief: sk-xr6.30

## This build
- Ticket: sk-xr6.30
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.30-move-recorded on feat/sk-xr6.30-move-recorded
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.30-move-recorded
- Base: fb7df03363a56ce4b9170a3a1d6497eb190db33b
- Report: ~/dev/utils/skills/builds/sk-xr6.30/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The worktree sweep's `--move` also migrates sibling worktrees that loop records name, into `<repo>-worktrees`, with every stored path rewritten so the build can still be resumed, restarted and retired. sk-6us's one-time move skips them (skills 21, docket 74 on 2026-12-20) because `loop.md` and Pi session discovery hold their absolute paths.


## Read first
- `docket show sk-xr6.30` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/worktree_sweep.py`: `recorded_paths`, `destination`, `inspect`, `sweep` (the `move` path).
- `skills/dispatch/scripts/test_worktree_sweep.py`.
- `skills/dispatch/recovery.md` → Sweep old worktrees, and how `launch.py resume` / `restart` and `closeout.py retire` find a build's worktree and Pi session (search `Worktree`, the loop lock and Pi session lookup in `launch.py` and `loop_record.py`).


## Tickets
sk-xr6.30

## Skills
- Use `tdd` at the CLI seam: real Git fixtures with a fixture `builds/<ticket>/loop.md`.
- First test red: a dry run with `--move` lists a recorded, idle, not-ended worktree as a move and names each file it would rewrite; today it keeps it with no move.
- Then: after `--apply --move`, the fixture's `loop.md` `Worktree` line names the new path, `git worktree list` agrees, and the fixture build resumes, restarts and retires through the real `launch.py` / `closeout.py` entry points (fake `hc` and docket as existing tests do).


## Decisions already made
- Rewrite the `Worktree` line under the loop lock that `loop_record.py` uses. Find every other stored copy of the path (Pi session lookup, Herdr cwd, scratch, docket's `builds/` records in a separate ticket checkout) and either rewrite it or prove in a test that lookup still works without rewriting. Report each one and which you did.
- Records in another repo's checkout (docket's `builds/`) are checked read-only in this ticket: the dry run lists what would change there; `--apply` refuses to move a worktree whose only record is in a checkout it was not given.
- Live builds never move: any live Herdr terminal in or under the worktree keeps it, as today.
- Never run `--apply` on this machine. Real migration is a later owner-run step.
- No change to the factory graph or docket.


## Scope and boundaries
- **Allowed:** `worktree_sweep.py`, `test_worktree_sweep.py`, `recovery.md` → Sweep old worktrees, and a small path-rewrite helper in `loop_record.py` if the lock lives there.
- **Off limits:** docket, `closeout.py`'s publish and gate code, `go-state.py`.
- **Sibling work:** sk-xr6.29 may run beside you in `worktree_sweep.py` (the untracked-files rule and dry-run listing). Keep your diff to the move path. sk-xr6.72 and sk-xr6.73 are in other files.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, including resume, restart and retire of a moved fixture build.
- A dry run on this machine's skills main checkout (`python3 skills/dispatch/scripts/worktree_sweep.py ~/dev/utils/skills --move`, no `--apply`) lists the recorded moves and rewrites; paste the summary in the report.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.30 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.30-move-recorded. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
