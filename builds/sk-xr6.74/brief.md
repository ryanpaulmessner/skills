# Brief: sk-xr6.74

## This build
- Ticket: sk-xr6.74
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.74-slot-redeem on feat/sk-xr6.74-slot-redeem
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.74-slot-redeem
- Base: 1c66e6fbb3940e5b1cd1f5000d3ee5c1ef4de67d
- Report: ~/dev/utils/skills/builds/sk-xr6.74/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Every build start and finishing turn takes its slot through docket, so two coordinators can't both start on the same free slot and push the machine past its build limit. docket-nwi.33 (merged 2026-12-22 as docket PR 518, 03b22871) made `docket slot redeem TICKET JOB GRANT_ID --json` consume the exact live grant in every ranked project; dispatch still starts some builds without redeeming.


## Read first
- `docket show sk-xr6.74` in the main checkout (the Wanted list is the spec).
- `~/dev/utils/docket/builds/docket-nwi.33/report.md` → "Remaining work" (read-only), and `docket slot redeem --help`, `docket slot launch-failed --help`, `docket capacity --json` (the `granted[]` and `launching[]` shapes).
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/launch.py`: the grant check and the bypass `grant is None or 'admission' not in grant` (~line 1543), `go`, `start`, `round`, `resume`, `review-start`, `--self`, and how a terminal is started and labelled.
- `skills/dispatch/launch.md` and `go-queue.md` → Slots.


## Tickets
sk-xr6.74

## Skills
- Use `tdd` at the CLI seam with the fake docket and Herdr the launch tests use.
- First test red: a grant without `admission` is started today without any `docket slot redeem` call; wanted: redeem first, then start, and the terminal carries `docket.launch=<launch.id>`.


## Decisions already made
- Follow the ticket's Wanted list exactly: redeem before `hc run` or a finishing turn (fix round, resume, review send); check `state=launching` and that `launch.ticket`, `launch.job` and `launch.id` match; label the terminal; start from `launch.admission.tip` only when present; keep the pre-command receipt and reconcile an uncertain reply against `launching[].id` and Herdr; call `docket slot launch-failed` only when no start occurred and none can still occur; `--self` redeems with `--self` and checks `state=running`, `job=self`, the ticket and the top-level `id`; remove the no-admission bypass.
- Hand sends to a live build on a `resume` grant go through the same redeem: give the coordinator a `launch.py` command for it (for example `launch.py send <ticket> --from <file>`) and update the docs to use it instead of a bare `hc send` on a `resume` grant.
- The installed docket on this machine predates nwi.33 (binary 18:33, merge 19:31); I have asked the docket coordinator to install it. Write and test against the fake docket; the live check below waits for the install. Don't install docket yourself.


## Scope and boundaries
- **Allowed:** `launch.py`, its tests, `launch.md`, `go-queue.md`, `SKILL.md` where it names the send.
- **Off limits:** docket, `closeout.py` beyond reading, the gate runner.
- **Sibling work:** sk-xr6.82 (gate runner in `closeout.py`) is in a fix round; queued publishes (sk-xr6.77, .35, .29, .75, .80, .81, .78, .26) land on main while you work; sk-xr6.26 touches `launch.py` prepare/go for research send-back. Keep your diff to slot redemption.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests: a grant without `admission` is redeemed before the terminal starts and the terminal carries the `docket.launch` label; a refused redeem starts nothing; an uncertain reply reconciles against `launching[]`; `launch-failed` only when no start happened; `--self` redeem; a `resume` send redeems first.
- If nwi.33 is installed before you finish, ask the coordinator to run the live check (a fresh grant shows under `launching` then `running` in `docket capacity --json`, with no "Started without a slot grant" warning); otherwise say in the report that it is pending.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.74 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.74-slot-redeem. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
