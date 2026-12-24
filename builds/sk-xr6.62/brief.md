# Brief: sk-xr6.62

## This build
- Ticket: sk-xr6.62
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.62-publish-base-moves on fix/sk-xr6.62-publish-base-moves
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.62-publish-base-moves
- Base: b70f38a729e906137362430bcf57ffdf4a0b83b3
- Report: ~/dev/utils/skills/builds/sk-xr6.62/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A publish whose gates pass ends with a pushed branch and a pull request even when main moved more than once while it ran. Today `closeout.py publish` absorbs one base move, re-gates, and on a second move stops with `base moved; sync and recapture`. On 2026-12-21, with gate runs near 20 minutes and a merge every 15 to 30 minutes, three publishes each passed their gates three or four times over two hours without ever pushing.


## Read first
- `docket show sk-xr6.62` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: the publish plan (`merge`, `gates`, `merge_moved_base`, `push`, `pull_request`), where `a.moved` is set and where the second move refuses; `require_gates`, `gate_record` and how a receipt's `tested` and `tip` differ.
- `skills/dispatch/closeout.md`: publish, and what the merge guard requires of an approved head.
- `.claude/skills/verify-merge-approval/SKILL.md`: run its check if you touch anything it lists.


## Tickets
sk-xr6.62

## Skills
- Use `tdd` at the CLI seam: `test_closeout.py` with its fake remote, moving the remote base twice during one publish.
- First test red: two base moves; expect a pushed branch and a pull request.
- Use the repo skills `verify-merge-approval` and `verify-factory-stage-log` before committing if their covered code changes.


## Decisions already made
- Choose between two designs and say why in the report: (a) keep re-merging and re-gating until the base holds still, bounded to a small number of rounds; or (b) once the gates passed on a head that contains a base, push it when the newer base still merges cleanly, and let the pull request show it is behind. Prefer the one that keeps "gates passed on the published head" true as the receipt records it.
- What an approved head must satisfy at merge time does not change. No gate is skipped for a head that was never tested.
- When publish still refuses, it prints the command to rerun and how many moves it absorbed.


## Scope and boundaries
- **Allowed:** `closeout.py` publish's base-move handling and its messages, `test_closeout.py`, the matching lines of `closeout.md`.
- **Off limits:** `closeout.py approved`, the merge guard hook in dotfiles, docket.
- **Sibling builds** in `closeout.py`: sk-xr6.54 (`approved`), sk-zss.6 (publish's review decision), sk-xr6.57 (retire logging), sk-xr6.61 (the checkout lock wait).
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. If it says the main checkout lock is busy, retry after a minute.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The two-move test passes; the bound, if any, is tested with a small configured limit.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.62 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.62-publish-base-moves. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
