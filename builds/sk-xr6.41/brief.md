# Brief: sk-xr6.41

## This build
- Ticket: sk-xr6.41
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.41-worker-scratch on feat/sk-xr6.41-worker-scratch
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.41-worker-scratch
- Base: feb7effbe938b9d728ebf6ef6da21c8ce18900d8
- Report: ~/dev/utils/skills/builds/sk-xr6.41/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A factory build that needs a throwaway helper terminal can mark it scratch through dispatch itself: `launch.py worker ... --scratch` starts the worker terminal with the label `scratch=1`, so orient and the watcher don't count it as a build. Without the flag, the `hc run` call is unchanged. Foreman's fm-0v5.7 build had to use a scratch-local hc wrapper for this.


## Read first
- `docket show sk-xr6.41` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/launch.py`: the `worker` subcommand (parser near line 2327, dispatch near line 2377) and the two places that already read `scratch` labels (near lines 239 and 486).
- `skills/dispatch/scripts/test_hc_calls.py` and `hc-contract.py`: the hc contract table every `hc` call shape must appear in (sk-xr6.32).
- `skills/dispatch/launch.md`: the paragraph on `launch.py worker`.


## Tickets
sk-xr6.41

## Skills
- Use `tdd` at the CLI seam: run `launch.py worker` against the suite's fake hc and assert on the recorded `hc run` argv.
- First test red: `worker --scratch` must put `--label scratch=1` on the `hc run` call. Second test: without the flag the argv is identical to today.


## Decisions already made
- A fixed `--scratch` flag, not a general `--label` passthrough: it is the smaller contract and the only label a worker needs today.
- No change to build terminals or their `ticket=` labels.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/launch.py` (the `worker` command only), its tests, the hc contract table and `test_hc_calls.py`, and the `worker` paragraph of `skills/dispatch/launch.md`.
- **Off limits:** `closeout.py`, the factory manifest, docket.
- **Sibling builds** also touch `launch.py` and are waiting to publish: sk-xr6.34 (grant redeem), sk-xr6.38 (pull pin), sk-6us (worktrees). Keep your diff inside the `worker` command so the merges stay trivial. sk-xr6.42 runs beside you in `closeout.py`.
- **Known red on the base:** two tests fail on main today and are fixed by sk-xr6.43's open pull request, which you cannot fetch: `test_go_after_pick_names_the_retire_command_then_launches` and `test_retire_keeps_a_live_answered_design_round` in `test_closeout.py`. Do not fix or touch them. If they are the only failures, say so in the report with the exact output; `closeout.py gate` will refuse to write a receipt, and the coordinator reruns the gates after the fix merges.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- A CLI test with fake hc shows `worker --scratch` runs `hc run` with `--label scratch=1`, and the call without the flag is unchanged.
- The hc contract table lists the new call shape and its scan passes.
- These gates pass, apart from the two known base failures named above:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.41 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.41-worker-scratch. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
