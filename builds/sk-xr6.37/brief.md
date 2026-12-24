# Brief: sk-xr6.37

## This build
- Ticket: sk-xr6.37
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-37-tally-phase-w on feat/sk-xr6.37-tally-phase-w
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-37-tally-phase-w
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.37/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`loop_record.py tally` becomes the one source for the four phase-W measures. Foreman's tally computes them from the Runner lines for now, and will drop that copy once this merges.
1. The number of builds followed fully from select to end. Builds followed only partway, or not watched, don't count.
2. The streak of agreed, fully followed builds. A disagreement resets it.
3. Review timing for acceptance 14: each review entry has its own time, and no exit falls in the same second. Report the number of violations.
4. Recovery, fallback and hold counts over the last five watched builds.


## Read first
- `docket show sk-xr6.37` in the main checkout.
- `skills/dispatch/scripts/loop_record.py`: tally, the Runner line format (decision 23) and the stage log. Also `test_loop_record.py`.
- `docs/specs/factory-runner.md`: the phase W decisions and the acceptance items, especially 12, 13 and 14. Quote the definitions you implement in the code.
- Foreman's report, read-only: `~/dev/utils/foreman/builds/fm-0v5.6/report.md`. Read the rows for acceptance 12, 13 and 14, which show how foreman computes these today. Its fixtures can guide yours. Example: ten builds give 10 complete, and the streak resets to 1 after a disagreement.


## Tickets
sk-xr6.37

## Skills
- Use `tdd` at the tally CLI, for both text and JSON output.
- Use fixture loop records with known Runner and stage lines, whose four numbers are worked out by hand.
- Old records without Runner lines tally exactly as before.


## Decisions already made
- The Runner line format doesn't change, and neither does foreman's watcher.
- Add the four measures to tally's existing output and JSON. Don't create a new command.


## Scope and boundaries
- **Allowed:** `loop_record.py` and `test_loop_record.py`. Change the spec only to state where these measures come from.
- **Sibling work:** sk-xr6.33, xr6.35 and xr6.36 are building but don't touch `loop_record.py`.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.
- In the report, give the exact JSON field names so foreman can switch to them.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.37 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-37-tally-phase-w. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
