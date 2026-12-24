# Brief: sk-xr6.61

## This build
- Ticket: sk-xr6.61
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.61-checkout-lock-wait on fix/sk-xr6.61-checkout-lock-wait
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.61-checkout-lock-wait
- Base: b70f38a729e906137362430bcf57ffdf4a0b83b3
- Report: ~/dev/utils/skills/builds/sk-xr6.61/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A gate or publish that needs the main checkout lock while a launch holds it waits for the lock instead of failing. Today it gives up after 5 seconds with `main checkout lock busy after 5s; retry`. On 2026-12-21 that failed two publishes after their gates had passed and two gate runs of a build, while the coordinator's `launch.py go` or `start` held the lock for a minute or more.


## Read first
- `docket show sk-xr6.61` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `lock_closed` (timeout 5) and every caller; the shared lock helper it uses (`repo_lock` in `ask.py` or its home) and `checkout_lock` in `instruct.py`.
- `skills/dispatch/scripts/launch.py`: where `prepare`, `go` and `start` take the same lock and for how long.


## Tickets
sk-xr6.61

## Skills
- Use `tdd` at the CLI seam: `test_closeout.py`, with a second process holding the lock.
- First test red: the lock is held for longer than 5 seconds; `closeout.py gate` waits and then runs, exit 0.


## Decisions already made
- Gates and publishes wait for the lock up to a bounded time measured in minutes, printing once that they are waiting. After the bound the refusal still says to retry.
- Keep the short timeout where a caller relies on failing fast; say which callers those are and why.
- If `launch.py` can hold the lock for less time without changing the order of its steps, do it; otherwise report why not. No change to what the lock protects.


## Scope and boundaries
- **Allowed:** the lock helper and its timeouts in `closeout.py`, `launch.py` and the shared helper; their tests.
- **Off limits:** docket, the publish steps themselves, `go-state.py`.
- **Sibling builds** in `closeout.py`: sk-xr6.54 (`approved`), sk-zss.6 (publish's review decision), sk-xr6.57 (retire logging). In `launch.py`: sk-xr6.52, sk-xr6.53, sk-xr6.56.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. If it says the main checkout lock is busy, retry after a minute.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI test passes and the bound is covered by a test with a short configured limit.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.61 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.61-checkout-lock-wait. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
