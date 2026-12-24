# Brief: sk-xr6.88

## This build
- Ticket: sk-xr6.88
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.88-live-design-images on fix/sk-xr6.88-live-design-images
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.88-live-design-images
- Base: 266636464f23f8ffa0b63c234d92f09308ee1f70
- Report: ~/dev/utils/skills/builds/sk-xr6.88/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`closeout.py design-images` publishes the pictures of a running build whose owner pick was "mockups from this build". This applies when a build launched with Design `None` turns out to be visible: `launch.md` → **Visible after launch**. Today it refuses anything but a mockups-only design round (`require(a.mockups, ...)` in `check_design_images`). On 2026-12-23 the docket coordinator pushed six PNGs to `pr-assets` by hand for docket-xg4.42.


## This round
**Review finding (Important, Spec; the coordinator's brief caused it):** the live case reads PNGs from the committed HEAD. To use it, the coordinator must commit mockup PNGs into the build branch. They would then ride the product pull request and its history as binary files, which design rounds never do, and `.pi/design` isn't ignored in every repo. The pictures belong only on `pr-assets`.

**What to change:**
- For the live case, read reviewed PNGs from the worktree file at `.pi/design/<ticket>/…`, exactly as the mockups round does: `path.is_file()`, then `picture_blob`.
- Also require that the PNG is **not tracked** in the build branch: `git ls-files --error-unmatch` fails for it. This way the publish never depends on, or encourages, committing them.
- Keep the `design` label check, the coordinator-terminal and worktree checks, the base check and the owner-name check.
- Drop `committed_design_image` and the separate `publish_design_images` branch if nothing else needs them.
- Update the tests:
  - A labelled live build with an untracked worktree PNG publishes.
  - A tracked PNG is refused, with a message saying to keep mockups out of the branch.
  - An unlabelled ticket is still refused.
- Update the `closeout.md` line: leave the PNGs uncommitted in `.pi/design`.


## Read first
- `docket show sk-xr6.88` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/launch.md` → **Visible after launch**, and the `launch.py design` command it names: what it records in `loop.md` for each pick.
- `skills/dispatch/scripts/closeout.py`: `check_design_images`, `publish_design_images`, `picture_commit`, `push_pictures`, and where `a.mockups` / `a.base_sha` are set.
- `skills/dispatch/scripts/test_closeout.py`: the existing design-images tests.
- `skills/dispatch/closeout.md`, where design-images is described.


## Tickets
sk-xr6.88

## Skills
- Use `tdd` at the `closeout.py design-images` CLI seam with the existing fixtures.
- First test red: a build whose loop records the "mockups from this build" pick, with PNGs at `.pi/design/<ticket>/…` in its committed head, is refused today.


## Decisions already made
- Accept exactly two cases: a mockups-only design round (unchanged), or a build whose `loop.md` records the owner's "mockups from this build" pick as `launch.py design` writes it. Read that record; add no new flag.
- Everything else still refuses, naming the pick it needs.
- Keep the coordinator-terminal, worktree, owner-name, PNG-path and base-ancestry checks. For the live build, the base is the build's recorded base. The pictures come from the committed head, not untracked files.
- One line in `closeout.md` (or `launch.md` → Visible after launch) saying design-images also covers this pick.


## Scope and boundaries
- **Allowed:**
  - `closeout.py`
  - `test_closeout.py`
  - `skills/dispatch/closeout.md`
  - `skills/dispatch/launch.md`
- **Off limits:** everything else.
- **Sibling work:** these PRs touch `closeout.py` and are merging or republishing:
  - sk-xr6.78: serial publishing.
  - sk-xr6.84: gate timing.
  - sk-xr6.65: abandonment.
  - sk-xr6.83: the fix-round preflight.
  Keep your diff inside the design-images functions and their tests.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) with `TMPDIR=/var/tmp`, one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The new tracked-PNG refusal test goes red on a2fcbd5 and green after; all design-images tests pass.
- These gates pass at the final head, recorded with `closeout.py gate` in its own Herdr terminal with `TMPDIR=/var/tmp`:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.88 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.88-live-design-images. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
