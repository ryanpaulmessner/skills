# Brief: sk-xr6.34

## This build
- Ticket: sk-xr6.34
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/xr6-34-grant-redeem on feat/sk-xr6.34-grant-redeem
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-34-grant-redeem
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.34/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Every dispatch start goes through one redemption of a current docket grant: new, `--self`, design and finishing jobs alike. A refusal leaves the job waiting. An interrupted launch reconciles the same launch identity and never starts a second turn. Docket's collision enforcement (docket-p9m.19.2, docket PR 471, merged) stays off until dispatch does this.


## This round
Merge round, no review findings yet. The ticket's blocker docket-p9m.19.2 has closed, so this build can now go to review, but the branch conflicts with main in `skills/dispatch/scripts/launch.py` (four blocks). Bring the branch up to date with local main (db165e1 or later) and make the suite pass on the merged head.

- `prepare`, `prepare_build` and the `prepare`/`go` branch of `main()` conflict. Main changed slot admission since this branch was cut: `prepare(args, project, *, after_pick_granted=False)`, `prepare --from` taking the ranked `after_pick` slot before writing (sk-xr6.52), the build name rule `<ticket id>-<slug>`, the claim of a granted pickup on launch (sk-xr6.44) and fix rounds for design rounds (sk-xr6.53). This branch adds `permit` and `prepare_slot`.
- Combine them so both hold: main's after-pick admission and name rule stay exactly as main has them, and this ticket's grant redemption applies on top. Do not drop either side's tests; where a test from one side contradicts the other's behaviour, stop and report it instead of choosing.
- Re-read docket's shipped contract for docket-p9m.19.2 (`docket slot --help`, `docket capacity --json`) now that it is closed, and confirm this branch's calls still match it. Say what you checked.
- Keep the diff to what the merge and that check need.


## Read first
- `docket show sk-xr6.34` in the main checkout, with its notes. The 2026-12-20 note holds docket's contract.
- Docket's proposal, read-only: the "Proposal for Dispatch" section of `~/dev/utils/docket/builds/docket-p9m.19.2/report.md`. Quote it in the code where you implement it. In short:
  1. A grant with no `admission` keeps today's flow.
  2. For an enforced grant, run `docket slot redeem TICKET JOB GRANT_ID --json` with exactly the grant's `job` and `admission.id`. Start only on success, from the returned `launch.admission.tip`. Carry `docket.launch=<id>` on the new Herdr terminal, or on the existing one before a finishing turn. Checked self starts use `--self` on the same redeem; it returns the refreshed pin as admission and records the start itself.
  3. An ambiguous interruption reconciles the same identity through `capacity --json` (`launching`) and matching Herdr turn evidence, and never spawns again.
  4. `docket slot launch-failed TICKET ID` runs only when the launcher can prove no start occurred and none can still occur. A missing terminal or a transport timeout is uncertainty, not proof.
- Docket's spec, read-only: `~/dev/utils/docket/docs/specs/collision.md`.
- `docket slot redeem --help`, `docket slot launch-failed --help`, `docket capacity --help`. Probe the real JSON shapes in a scratch docket repo, and never against this repo's real grants.
- `skills/dispatch/scripts/launch.py`: go, start, restart, resume, round, fallback, the `--self` path, design rounds, finishing jobs and `factory_step`. Also `skills/dispatch/launch.md`, `models.md` and `recovery.md`.
- `.claude/skills/verify-factory-stage-log/`: use it if launches become stage events or `launch.py`'s `factory_step` calls change.


## Tickets
sk-xr6.34

## Skills
- Use `tdd` at the `launch.py` CLI, with real git and fake docket and hc.
- In enforcement mode, each of these refuses before spawning:
  - a wrong job
  - a lapsed grant
  - a changed target
  - a newly overlapping PR (docket's redeem refusal)
- A race or retry can't create two turns for one redemption. That includes `--self` and fixes sent into a live terminal.
- End-to-end tests cover an interruption before launch and one after launch.
- In record-only mode (no `admission`), today's launches behave exactly as they do now.
- Score and approval tests pass unchanged.


## Decisions already made
- There's one redeem step, called by every start path.
- The legacy flow runs when there's no `admission`.
- Docket's grant and reservation logic doesn't change.


## Scope and boundaries
- **Allowed:** `launch.py` and its tests, plus the launch, models and recovery docs. Change `closeout.py` only where it starts a turn (fix rounds, tip merge), through the same redeem step.
- **Sibling work:** these change `launch.py` or `closeout.py` and are waiting to publish. Keep your diff on the redeem seam, and expect to merge main more than once:
  - sk-xr6.33 (after-pick)
  - sk-dlo (build names)
  - sk-xr6.38 (publish pins)
  - sk-xr6.35
  - sk-zss.2
  - sk-c5p
- This build is medium risk: it touches every launch path in every repo. Report any path you couldn't route through redeem.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The merge is committed, the worktree is clean, and these gates pass on the merged head, recorded with `closeout.py gate` in its own Herdr terminal (if it says the main checkout lock is busy, retry after a minute):
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- Run the gates once on the merged head and report; do not chase later tip moves.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.34 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-34-grant-redeem. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
