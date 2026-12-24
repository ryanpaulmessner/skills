# Brief: sk-xr6.44

## This build
- Ticket: sk-xr6.44
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.44-self-claim on fix/sk-xr6.44-self-claim
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.44-self-claim
- Base: feb7effbe938b9d728ebf6ef6da21c8ce18900d8
- Report: ~/dev/utils/skills/builds/sk-xr6.44/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When the coordinator starts its own change on a slot grant, the ticket shows as being worked. Today `launch.py go <ticket> --self` claims only tickets whose pickup reads `unclaimed`. On 2026-12-21 sk-xr6.43 had a `new` grant, so its pickup read `granted`: `go --self` took the slot and logged the build stage, but the ticket stayed open, `docket stalled` said "Nothing is working on this", and the Stop check blocked the coordinator's turn until it claimed the ticket by hand.


## Read first
- `docket show sk-xr6.44` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/launch.py`: the `go` and `--self` claim block (near line 2316) and the delegated launch's claim loop (near line 1842).
- `skills/dispatch/scripts/test_launch.py`: the existing `--self` and claim tests and their fake docket.
- `skills/dispatch/go-queue.md`: the pickup values (`unclaimed`, `granted`, `waiting_for_slot`, `building`).


## Tickets
sk-xr6.44

## Skills
- Use `tdd` at the CLI seam: run `launch.py go --self` against the suite's fake docket and assert on the recorded docket calls.
- First test red: with the ticket's pickup `granted`, `go --self` must run `docket update <ticket> --status in_progress`.


## Decisions already made
- Claim by ticket status, not by pickup: `go --self` claims each build ticket (primary and `--also`) that is not already in progress.
- Check the delegated launch's claim loop for the same gap. Fix it there only if a test shows a granted or slot-waiting ticket is left open after a confirmed first startup; otherwise report what you found and leave it.
- Docket's pickup and stalled rules do not change.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/launch.py` (the two claim sites only) and `test_launch.py`.
- **Off limits:** `closeout.py`, docket, the slot ask.
- **Sibling builds** also touch `launch.py`: sk-xr6.41 (the `worker` command, waiting for a slot), and sk-xr6.34, sk-xr6.38 and sk-6us, waiting to publish. sk-xr6.42 runs beside you in `closeout.py`. Keep your diff inside the claim sites so the merges stay trivial.
- **Known red on the base:** two tests fail on main today and are fixed by sk-xr6.43's pull request, which you cannot fetch: `test_go_after_pick_names_the_retire_command_then_launches` and `test_retire_keeps_a_live_answered_design_round` in `test_closeout.py`. Do not fix or touch them. If they are the only failures, say so in the report with the exact output; `closeout.py gate` will refuse to write a receipt, and the coordinator reruns the gates after the fix merges.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- A CLI test with fake docket shows `go --self` on a ticket whose pickup is `granted` runs `docket update <ticket> --status in_progress`, and a ticket already in progress is not updated again.
- These gates pass, apart from the two known base failures named above:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.44 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.44-self-claim. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
