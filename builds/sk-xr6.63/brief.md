# Brief: sk-xr6.63

## This build
- Ticket: sk-xr6.63
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.63-name-limit on fix/sk-xr6.63-name-limit
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.63-name-limit
- Base: b70f38a729e906137362430bcf57ffdf4a0b83b3
- Report: ~/dev/utils/skills/builds/sk-xr6.63/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`launch.py go` and `prepare` refuse a build name Herdr will not accept, before creating anything. Today a name over 32 characters is accepted; the failure appears only at `start` on the slot grant, when `hc run` refuses the name, the loop is marked `Launch: attempted`, and `restart` would retry the same name. On 2026-12-21 this hit sk-xr6.54 (33 characters) with three more prepared builds waiting to fail the same way.


## Read first
- `docket show sk-xr6.63` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/launch.py`: the `--name` argument and its check (`expected build name <ticket id>-<slug>`), `prepare`, and where `hc run --name` and the `herdr.space` label use the name.
- `hc schema` or `hc run --help`: the exact name rule. The refusal read: "use 1-32 of a-z 0-9 - _ . starting with a letter or digit, not shaped like an id (t7)". Probe it rather than trusting this quote.
- `skills/dispatch/SKILL.md` and `launch.md`: where the name form is stated.


## Tickets
sk-xr6.63

## Skills
- Use `tdd` at the CLI seam: `test_launch.py` with the suite's fakes.
- First test red: `launch.py prepare` with a 33-character name exits 2 naming the limit and the length, and creates no worktree, branch or loop.


## Decisions already made
- Check the full Herdr name rule up front in the one place names are validated, for `go` and `prepare` alike.
- State the limit in the argument help and where `SKILL.md` gives the name form.
- For a build already prepared with a bad name, add the smallest scripted rename (name only: loop and brief; worktree and branch untouched) only if it fits in a few lines beside the existing record code; otherwise report why the up-front refusal is enough.


## Scope and boundaries
- **Allowed:** `launch.py` name validation (and the small rename if taken), `test_launch.py`, the name lines of `SKILL.md` and `launch.md`.
- **Off limits:** `closeout.py`, docket, Herdr.
- **Sibling builds** in `launch.py`: sk-xr6.52 (PR open: `prepare --from`), sk-xr6.53 (`round` and `check_approval`), sk-xr6.56 (`FACTORY_STEPS`), sk-xr6.61 (lock wait).
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. If it says the main checkout lock is busy, retry after a minute.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI test passes; a 32-character name still prepares.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.63 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.63-name-limit. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
