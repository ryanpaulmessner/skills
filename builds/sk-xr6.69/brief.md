# Brief: sk-xr6.69

## This build
- Ticket: sk-xr6.69
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.69-capture-carry on fix/sk-xr6.69-capture-carry
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.69-capture-carry
- Base: 6538341aac230397d1986f8af09e4bffe7465e00
- Report: ~/dev/utils/skills/builds/sk-xr6.69/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`closeout.py publish` keeps a design pull request's `Captured: <base> <head>` line when the change from the captured head to the publish head touches nothing the screens are built from, and when it does refuse, it names the changed paths that forced the recapture. Today any move of main, or publish's own merge of main, forces a fresh capture. On 2026-12-21 docket-1ph.4 was refused three times (6ee38e4a, 29730edb, then the merged head 3131ee0c) although main's only change was test-only; each refusal cost a slot grant and a build round.


## Read first
- `docket show sk-xr6.69` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `check_captures` (the `Captured:` line must equal `a.capture_head`), the `a.marked` block in the body check that sets `a.capture_head` and reads the `closeout-body-pending` file, `documents()` (the `CODE` early return requires `a.head == a.capture_head`; the later `git diff --quiet a.capture_head a.head` excluding `builds` and the ticket/spec files), and `posted_body()` (rewrites `Captured:` to name the PR head for docket).
- `skills/dispatch/closeout.md`: the design PR / Captured steps.
- The existing Captured and pending-file tests in `test_closeout.py`.


## Tickets
sk-xr6.69

## Skills
- Use `tdd` at the CLI seam: `test_closeout.py` with real throwaway Git repos and the fake docket and gh.
- First test red: a design PR body with `Captured: main H1`; main gains a commit that changes only a test file; `publish` merges main (head H2) and publishes without asking for a recapture; the posted body names H2.


## Decisions already made
- Accept the recorded `Captured:` head (the one in pr.md, which must be an ancestor of the publish head) when `git diff <captured head> <publish head>` touches only these paths: `builds/`, `tickets/`, `docs/specs/` files publish already excludes, any `*.md` file, and test files (`test_*.py`, `*_test.*`, anything under a `tests/` or `test/` directory). A repo may name the paths its screens are built from in its `.factory/imports/house.yaml` (read the existing `repo_factory.py` loader; if adding a key there is more than a few lines, skip the repo override and say so in the report).
- Any other changed path keeps today's refusal, with the message listing up to ten of those paths: `recapture the final comparison: <paths> changed since <short captured head>; put "Captured: <base> <head>" in Evidence`.
- The body posted to GitHub still names the PR head (docket requires it), via `posted_body()`.
- The captured base in the line may differ from the current base under the same rule (the diff decides, not the base SHA).
- No change to docket.


## Scope and boundaries
- **Allowed:** `closeout.py`, `repo_factory.py` if the override is small, their tests, and the Captured lines in `closeout.md`.
- **Off limits:** docket, `launch.py`.
- **Sibling builds** in `closeout.py`: sk-zss.6 (publish refuses without a review), and open PRs for sk-xr6.38 (pull pin), sk-6us, sk-xr6.67 and sk-1fi (retire). Keep your diff to the capture checks.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests: the test-only move above publishes; a main commit changing a source file refuses and names that file; a captured head that is not an ancestor of the publish head refuses; existing Captured and pending-file tests pass unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.69 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.69-capture-carry. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
