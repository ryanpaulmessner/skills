# Brief: sk-xr6.53

## This build
- Ticket: sk-xr6.53
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.53-design-fix-round on fix/sk-xr6.53-design-fix-round
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.53-design-fix-round
- Base: 688856728f4619296871f8d74da8689bf3dfc8e1
- Report: ~/dev/utils/skills/builds/sk-xr6.53/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When a design round's mockups need another pass, `launch.py round` starts the fix round. Today the launcher refuses it as an invalid pick, so a mockup round can never be sent back. Foreman's fm-0v5.10 build found this through runner row 8.


## Read first
- `docket show sk-xr6.53` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/launch.py`: `DESIGN_ROUND` and `check_approval` (near lines 350-400; `mockups = launching and lines == [DESIGN_ROUND]`), its three call sites (near lines 923, 1031 and 1743), and `round`.
- `skills/dispatch/scripts/test_launch.py`: the existing design round and fix round tests.
- `skills/dispatch/launch.md`: "Design round" and "Fix round".


## Tickets
sk-xr6.53

## Skills
- Use `tdd` at the CLI seam with the suite's fake docket and hc.
- First test red: launch a design round, let its terminal finish, then run `launch.py round <ticket> --from <findings>`; today it fails with the design error, and it must start the round.


## Decisions already made
- A round or resume of a build whose loop records a design round accepts the recorded mockups-only line. A first launch is unchanged.
- A real build still cannot record or run on the mockups-only line; a mockup round never stands in for an owner's pick.
- Change the narrowest thing: the argument `start` passes, or the condition in `check_approval`. Say which and why.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/launch.py` (`check_approval` and its call in `start`) and `test_launch.py`.
- **Off limits:** `closeout.py`, the factory manifest, docket.
- **Sibling builds** also touch `launch.py`: sk-xr6.41 (the `worker` command, waiting for a slot), sk-xr6.34, sk-xr6.38 and sk-6us (waiting to publish), and sk-zss.4 (`FACTORY_STEPS`, in review). Keep your diff inside the two sites named above.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- A CLI test shows a fix round on a finished design round starts; a real build's round with a pick line is unchanged; a real build still refuses the mockups-only line.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.53 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.53-design-fix-round. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
