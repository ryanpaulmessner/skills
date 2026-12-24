# sk-yrv build report

## Changed

- `skills/dispatch/scripts/go-state.py --grants` reports docket’s full `granted` entries in the coordinator’s scope and treats a grant as board work even when the stalled board is empty. Neither `next` nor `remaining` supplies a grant. The explicit flag matters: the ordinary board read used by background rechecks and Stop hooks does not add a capacity read that could clear a project pause unattended. The existing legacy lookup for running labels is unchanged.
- `skills/dispatch/{SKILL.md,go-queue.md,launch.md}` tells coordinators to act on the matching ticket and job from a notice or their own read. It spells out the 10-minute lapse, requeue, and the project read that clears the pause. Design rounds and finishing jobs without grants stay as slot waits, not holds or owner steps. `models.md` already requires a step-up grant; `closeout.md` had no capacity instructions to change. No sibling sections in `launch.md` or `closeout.md` were edited.

## Evidence

- TDD at the CLI with fake `docket`: `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py -k test_reports_capacity_grants_even_when_the_board_is_empty` first got exit 4 and no grant on both board paths instead of exit 0. The scope test initially leaked the other coordinator’s grant; the background test caught an unconditional capacity read. After the fixes, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py` ran 55 tests, `OK`. The contradictory-capacity fixtures put decoys in `next`, both with zero `remaining` and with positive `remaining` but no actual grants.
- Documentation check: 0/5 baseline readers could recover the 10-minute lapse and project pause from the old docs; 5/5 already understood that a design wait did not need a hold. The updated numbered Slots procedure and job-to-command mapping led 5/5 fresh readers to reread capacity, explain lapse/requeue/pause, wait for a fresh matching fix-round grant, and leave the mockup as a slot wait. Repeated against final docs: 5/5. Read-only Pi terminals stopped: baseline `t3wd t3wf t3wg t3wh t3wj`; first updated run `t3wp t3wq t3wr t3ws t3wt`; final run `t439 t43b t43c t43d t43f`.
- `docket check` in the main checkout: `valid: true`, no errors, unrelated warning for all-children-closed epic `sk-i4k`. `git diff --check` against the brief’s base was clean.

## Review findings

- **Standards — Ready.** Fixed a stray test-fixture blank line. The change consumes a docket snapshot; it adds no second slot lifecycle or slot arithmetic. No open findings.
- **Spec — Ready for in-scope files.** Aligned the unpark/recheck wake rows with `--grants`. Verified notice and own-read paths, matching job, lapse, pause and mockup wait instructions. Declined to judge hook implementation (dotfiles) and docket scheduling (read-only dependencies).
- **Risk — Ready for in-scope files.** Fixed the initial unconditional capacity probe: docket treats a repo capacity read as an acknowledgement, so passive callers must not use the new probe. The CLI test makes the fake capacity endpoint fail if called and still gets a successful passive board read (exit 4), while explicit reads report grant data and respect initiative ownership. A displayed snapshot is not admission: the untouched launcher rereads capacity and enforces ticket/job/expiry; its tests ran in both suites. No remaining in-scope findings.

## Remaining work / not verified

- Dotfiles follow-up: `~/.claude/hooks/stalled-go.py:not_queued` only treats `capacity.waiting` as accounted, so the compatibility fallback can call a granted job stalled and suggest recording a hold. Have the hook account for docket’s grants as well as waits, test a `granted` record with a job and expiry, and prefer a passive source for hook probes so Stop does not acknowledge a lapsed project’s pause on a coordinator’s behalf. `docket-owner.py` has no slot-queue arithmetic; its `remaining` variables are command time budgets. `pi/house-guard/agy-hook.py` likewise only measures time left. Neither needs a change for this task.
- The live machine’s capacity read at intake had `granted: []`. No live grant was created, started, or deliberately lapsed for this build; grant behavior was exercised through the CLI fixtures and covered by the launcher’s tests. No browser checks or preview were in scope.

## Commits and final gate

- `462639f6cdc1cc5a077d46efbef455a4c8c6a8da` — grant-based queue instructions and CLI.
- `b25fee2a0d0bafb8630a105357d7bbc491ec71a0` — required standalone cherry-pick of `81919a6` (sk-xr6.24, PR 269 baseline fixes).
- `8231eb1391c143c61193a3084f920af752596c53` — consistent coordinator wake instructions and final tested HEAD.

`closeout.py gate sk-yrv` ran from the main checkout, executing these commands in the worktree in order (all exit 0):

1. `python3 scripts/check.py`
2. `node pi/house-guard/test.ts`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Terminal `t438` exited 0 with `check_gate sk-yrv: ok` and `gates feat/sk-yrv-grant-queue: ok`. Receipt: `~/dev/utils/skills/builds/sk-yrv/gates.json`. The first bash-tool invocation timed out before recording a receipt; the full rerun in Herdr passed at the same HEAD.
