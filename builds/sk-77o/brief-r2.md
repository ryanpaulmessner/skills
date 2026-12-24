# Brief: sk-77o

## This build
- Ticket: sk-77o
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/77o-publish-lock on fix/sk-77o-publish-lock
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): 77o-publish-lock
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-77o/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When publish's push meets the main checkout lock held by another dispatch command, it waits for the lock to free and says who holds it. It no longer fails after five seconds, once its gates have already passed.


## This round
Merge round, with a narrowed goal. The coordinator (t5c8) read your report and diff. Since this branch was cut, main merged sk-xr6.61 (PR 299), which already makes the main checkout lock wait 180 seconds in `closeout.py` (`CLOSEOUT_GIT_LOCK_TIMEOUT`, overridable with `DISPATCH_GIT_LOCK_TIMEOUT`) and prints `waiting for main checkout lock`. That covers the wait half of this ticket. What main still lacks is the holder: a timeout says `lock busy after Ns; retry` without naming who holds it.

- Merge local main (6538341 or later). It conflicts in `ask.py`, `closeout.py`, `sync-main.py` and `test_closeout.py`.
- Take main's wait exactly: its timeout constant, environment override, phases and wait message. Drop this branch's 120-second push budget and anything that duplicates main's wait.
- Keep your holder diagnostics on top: the `.git/dispatch-git-holder` sidecar written by lock takers (diagnostics only, never deciding the lock), the wait line and timeout naming the command and PID when a holder record is readable, and silent fallback for missing, stale or unreadable records.
- Keep your tests that still apply (holder named in wait and timeout, sidecar cleaned up, bad records ignored); drop or adapt those that only tested the 120-second budget. Where a test from one side contradicts the other's behaviour, stop and report it instead of choosing.
- Update `## Changed` in the report to describe the narrowed change.


## Read first
- `docket show sk-77o` in the main checkout.
- `skills/dispatch/scripts/ask.py` around line 57: the lock helper that raises "lock busy after {timeout}s; retry". Also find every caller and its timeout (`grep -rn "lock(" skills/dispatch/scripts`).
- The push step in `closeout.py`'s `publish`.


## Tickets
sk-77o

## Skills
`tdd` at the CLI with real git:
- Another process holds the lock for a few seconds. Publish's push waits, prints the holder once, then succeeds.
- The lock is held past the bound. Publish fails and names the holder: its command and pid, if the lock records them.

Keep the test fast by passing a short bound to the test, not by sleeping 120 seconds.


## Decisions already made
- A longer, bounded wait for publish's push only, about 120 seconds. Other callers keep their timeouts.
- If the lock doesn't record its holder, add the holder's command and pid to the lock file. Readers must still accept a lock file without them.


## Scope and boundaries
- **Allowed:** `ask.py`'s lock helper, `closeout.py`'s push step, and their tests.
- **Off limits:** what takes the lock, and docket.
- **Running siblings:**
  - sk-6us (t3wk): `closeout.py` retire, `launch.py`
  - sk-xr6.27 (t3xb): `closeout.py` documents step
  - sk-yrv (t3wb)
  - sk-mk2 (t3x0)

  Keep to the push step. The coordinator resolves conflicts at publish.
- **Main's broken tests:** main fails two tests until PR 269 (sk-xr6.24) merges. Cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit before recording gates.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The merge is committed, the worktree is clean, and these gates pass on the merged head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- Run the gates once on the merged head and report; do not chase later tip moves.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-77o --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/77o-publish-lock. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
