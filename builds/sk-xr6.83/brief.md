# Brief: sk-xr6.83

## This build
- Ticket: sk-xr6.83
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.83-fix-preflight on docs/sk-xr6.83-fix-preflight
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.83-fix-preflight
- Base: b3abcea2e551ca3495e7aa9ae1171699e0a481aa
- Report: ~/dev/utils/skills/builds/sk-xr6.83/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A fix round for a failing check reruns only that test before it asks for a full gate. On 2026-12-22 in docket (docket-nwi.51), a fix-round build ran a full `closeout.py gate` (about 10 minutes plus the wait for a gate slot) to learn whether its fix worked; running the failing test alone went red and green in 2.5 s.


## Read first
- `docket show sk-xr6.83` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/closeout.md` → the **checks failed** item and the fix-round steps it points to; `skills/dispatch/launch.md` → fix rounds (what a round brief carries).
- `~/dev/utils/docket/builds/docket-nwi.51/report.md` → "Proposed fix-round targeted check" (read-only) for docket's form of the command.


## Tickets
sk-xr6.83

## Skills
- Docs only; use `writing-for-agents` for the wording. No code.


## Decisions already made
- In **checks failed**, the coordinator's fix round names the failing test and the command that runs it alone, taken from the failing gate log in the repo's own form. The build runs that command first, fixes and reruns it until it passes, and only then runs the full recorded gate. A pass of the single test never replaces the full gate.
- Keep it repo-neutral; give docket's cargo form (`nice -n 19 env CARGO_BUILD_JOBS=3 RUST_TEST_THREADS=3 INSTA_UPDATE=no mise exec -- cargo test --locked -p <pkg> --test <binary> <name> -- --exact`, `--lib` for unit tests) and a Python unittest form as examples.
- Terse: two or three sentences where the reader already is; no new section.


## Scope and boundaries
- **Allowed:** `skills/dispatch/closeout.md`, and one line in `launch.md` only if the round brief template needs it.
- **Off limits:** scripts.
- **Sibling work:** queued publishes (sk-xr6.75, .80, .81, .78, .26, .82, .74) change `closeout.md` in other sections; keep to the checks-failed item.
- **Load:** run the gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`).


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- A coordinator reading **checks failed** knows to name the failing test and its single-test command in the round, and a build reading the round knows to run it before the full gate.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.83 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.83-fix-preflight. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
