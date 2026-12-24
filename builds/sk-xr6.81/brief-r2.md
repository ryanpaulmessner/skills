# Brief: sk-xr6.81

## This build
- Ticket: sk-xr6.81
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.81-owner-name on fix/sk-xr6.81-owner-name
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.81-owner-name
- Base: 6dc28d37a1827b9ff99b829056d803cbd66db29d
- Report: ~/dev/utils/skills/builds/sk-xr6.81/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Pictures pushed to the public `pr-assets` branch can't carry the owner's real name. On 2026-12-22 the design mockups for docket-c9s.7 had fixture text crediting a request to the owner by first name ("Raised by <owner> in owner chat"); the docket coordinator caught it by eye before pushing. Nothing enforced it.


## This round
Review finding (Important, Spec): `capture_sources` makes `check_owner_names` read every file the branch changed in full, so text that is already on the base counts. In this repo `skills/dispatch/SKILL.md`, `AGENTS.md` and other docs already name the owner; any build with an evidence manifest that edits one of them is refused by the manifest publish path for a mention it did not add, and there is no way past it.

- For tracked files, check only lines the branch adds: `git diff -U0 --no-renames <base> --` and its `+` lines (not the `+++` headers), reporting the file and its new line number.
- Untracked files, the `.pi` capture fixtures, the report or `pr.md`, and the design pack are still read in full.
- Same rule in `design-images` (prototype branch against `base_sha`) and in manifest publish.
- Add a test: a tracked file that already names the configured owner on the base, edited elsewhere by the branch, passes; adding a line with the name in that file is refused with its file and line.


## Read first
- `docket show sk-xr6.81` in the main checkout.
- `AGENTS.md` in the worktree.
- Every path that pushes to `pr-assets`: in `skills/dispatch/scripts/closeout.py`, `picture_commit` (~555), the picture table (~540), `submit(… 'git', 'push', 'origin', f'{pin}:refs/heads/pr-assets')` (~1273) and the design-round mockup path (`[<ticket> images]` in `skills/dispatch/closeout.md`); `skills/dispatch/scripts/file-design-question.py` (`load_proposal`, `file_question`). Grep for any other `pr-assets` push.
- What a design round leaves behind: the prototype fixture files and report that the pictures were rendered from (see `launch.md` → design round, and an existing `builds/<ticket>/` design report for the layout).


## Tickets
sk-xr6.81

## Skills
- Use `tdd` at the CLI seam of the publish path(s) with real Git fixtures, as the existing pr-assets tests in `test_closeout.py` and `test_file_design_question.py` do.
- First test red: with an owner name configured as `Alex`, a design round whose fixture text says `Raised by Alex in owner chat` is pushed to `pr-assets` today; wanted: refused before any push, naming the file and line.


## Decisions already made
- The names come only from local, untracked config: an environment variable (for example `DISPATCH_OWNER_NAMES`, comma-separated) or a file under `~/.config/` you choose and document. Never from a tracked file. Never put the real name in code, tests, docs or the report: tests use made-up names like `Alex`.
- Match whole words, case-insensitively, in text files of the round's prototype fixtures and its report (skip binary files). Pictures themselves are not OCR'd.
- With no names configured, the check refuses with "owner names not configured" and how to set them, rather than passing.
- `Raised by Sam in owner chat` with `Alex` configured passes.
- One shared check function used by every pr-assets push path.


## Scope and boundaries
- **Allowed:** `closeout.py` (pr-assets paths only), `file-design-question.py`, their tests, a short paragraph in `closeout.md` or `launch.md` (design rounds) on configuring the names.
- **Off limits:** docket, the dotfiles hooks, `launch.py` beyond reading.
- **Sibling work:** sk-xr6.80 (`instruct.py`) runs beside you; queued publishes touch `closeout.py` retire, research and merge sites. Keep your diff to the pr-assets paths.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The new test goes red on the current head and green after the change; the existing `picture_publish`, `design_images` and `test_file_design_question` tests still pass.
- These gates pass at the final head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.81 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.81-owner-name. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
