# Brief: sk-xr6.32

## This build
- Ticket: sk-xr6.32
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-32-hc-contract on fix/sk-xr6.32-hc-contract
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-32-hc-contract
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.32/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After an hc upgrade, the contract check exercises every hc call shape the house scripts rely on, against the real installed hc. A static scan stops a new hc call from landing unchecked. The trigger: docket's Mac updater broke silently on hc 0.1.23, because `exec --json` now base64-encodes stdout and stderr, and `exec` forwards stdin only with `-i`.


## Read first
- `docket show sk-xr6.32` in the main checkout.
- `skills/dispatch/scripts/hc-contract.py` and `test_hc_contract.py`. sk-mk2 made its wait deterministic by dropping `HC_TERMINAL_ID` on the explicit-address wait; keep that.
- `skills/dispatch/scripts/hc_version.py`.
- Every hc call in these places:
  - `skills/dispatch/scripts/*.py`
  - `skills/dispatch/scripts/coordinator-start`
  - `pi/house-guard`

  Find them with `rg -n "'hc'," skills/dispatch/scripts pi/house-guard` and `rg -n '"hc"' pi`.
- `hc --skill` and `hc --version`. Probe each subcommand's real flags and JSON fields with throwaway terminals, and clean up every terminal you start.


## Tickets
sk-xr6.32

## Skills
- Use `tdd`.
- `hc-contract.py`: add the call shapes the scripts use but the contract doesn't cover yet, with their flags and the JSON fields the scripts read:
  - `keys`
  - `interrupt`
  - `exec` (plain output; the `coordinator-start` probe)
  - `label`
  - `ls --label`
  - `ls --all`
  - `run --bg`
- New static scan test, `test_hc_calls.py`: it lists every hc subcommand and flag set in the scripts and fails when `hc-contract.py` doesn't cover one. Make it data-driven: one declared table of covered shapes, used by both the contract and the scan.
- Show each of these fails on purpose:
  - the contract run against a fake old-shape `exec`
  - a script with an uncovered hc call


## Decisions already made
- Docket's and dotfiles' hc callers belong to their coordinators. Do a read-only scan of `~/dev/utils/docket` and `~/dev/dotfiles` for hc calls and list them in the report, grouped by subcommand and file.
- hc itself doesn't change.


## Scope and boundaries
- **Allowed:** `hc-contract.py`, its tests, the new scan test, and `hc_version.py` if it needs to change.
- **Off limits:** docket, dotfiles, hc.
- **Other builds:** several PRs that touch `closeout.py` and `launch.py` are publishing. You don't touch those files.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- `python3 skills/dispatch/scripts/hc-contract.py` passes on hc 0.1.23.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 skills/dispatch/scripts/hc-contract.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.32 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-32-hc-contract. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
