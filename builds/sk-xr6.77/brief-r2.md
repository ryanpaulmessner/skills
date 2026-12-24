# Brief: sk-xr6.77

## This build
- Ticket: sk-xr6.77
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.77-nogo-stopped on fix/sk-xr6.77-nogo-stopped
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.77-nogo-stopped
- Base: 3c420155bb5c0dc6fca9ad0fd70e68fa2751f15f
- Report: ~/dev/utils/skills/builds/sk-xr6.77/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`go-state.py` raises a stopped build at the next coordinator wake even when its ticket has no Go mark. On 2026-12-22 docket-e7x.5's build (t64k) waited 16 hours on "Awaiting coordinator instruction" after a gate failure; its ticket had `go: null` (started from a Mac request), and `go-state.py` takes `needs_attention` only from `docket stalled`, whose tickets are the Go queue.


## This round
Review finding (Important, Risk): `stopped_outside_stalled` validates every row of `hc ls --json` and raises `incomplete hc terminal list` if any live terminal anywhere (89 today, across this machine and the Mac, every repo and every app) has a status outside `None, working, done, idle, blocked, error`, or a duplicate address. One unrelated terminal with a new or odd status, for example a future Herdr status value, would make `go-state.py` exit 1 for every coordinator, which blocks each wake on an unknown read.

- Validate only what the check depends on: the rows whose address is a candidate's recorded `Terminal`. An unparseable `hc ls` payload (not a list, missing `address`/`state` on a row) still fails closed; an unrelated row with an unknown status is ignored.
- A candidate's own row with an unknown status still fails closed, as now.
- Keep the remote-machine check for candidate addresses on another machine.
- Add a test: an unrelated live terminal with status `"waiting"` (not a candidate) does not change the result; the same status on a candidate's terminal exits 1.


## Read first
- `docket show sk-xr6.77` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/go-state.py`: the module docstring's output keys, `STOPPED`, `stopped_builds` (~220), where `unreported` is computed (report file newer than brief), and how the Herdr and docket reads fail closed (exit 1 = unknown).
- `skills/dispatch/scripts/test_go_state.py` (or wherever go-state is tested; grep) and its fake docket and hc.
- `skills/orient/SKILL.md` step 1 for how builds are told apart from issue chats (`role=issue-chat`) and scratch terminals (`scratch=1`).


## Tickets
sk-xr6.77

## Skills
- Use `tdd` at the CLI seam with fake docket and hc.
- First test red: a live terminal labelled `ticket=x-2` (no Go on x-2, so absent from `docket stalled`), native status `done`, with `builds/x-2/loop.md` naming it and no report newer than the brief, appears under `needs_attention` with kind `turn_ended` and its terminal. Today it does not.


## Decisions already made
- Scope: live terminals with a `ticket=` label whose ticket belongs to this repo's main checkout (match by the loop record's `Terminal` field, as recovery does), excluding `role=issue-chat` and `scratch=1`.
- Kind from native status: `done` or `idle` → `turn_ended`, `blocked` → `build_blocked`, `error` → `build_error`. `working` is not raised.
- Not raised when the ticket's current report is newer than its current brief (that is `unreported`'s job), or when the ticket is already in `docket stalled`'s rows (no duplicates).
- A failed or incomplete Herdr read makes go-state exit 1, as other unknown reads do; never an empty list.
- No change to docket.


## Scope and boundaries
- **Allowed:** `go-state.py`, its tests, a line in `skills/dispatch/go-queue.md` Wake-ups if the new rows need saying.
- **Off limits:** docket, `launch.py`, `closeout.py`.
- **Sibling work:** sk-xr6.75 (closeout merge sites) and sk-xr6.76 (instruct.py) are in other files.
- **Load:** desktop load has been around 30. Run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The new test goes red on the current head and green after the change; `test_go_state.py` and `test_harness_question.py` pass.
- These gates pass at the final head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.77 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.77-nogo-stopped. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
