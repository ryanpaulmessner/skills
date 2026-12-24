# Brief: sk-xr6.55

## This build
- Ticket: sk-xr6.55
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.55-reviewed-not-unreported on fix/sk-xr6.55-reviewed-not-unreported
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.55-reviewed-is-reported
- Base: 07ac1ce87acdef92ee3ef9590092029100a8d27b
- Report: ~/dev/utils/skills/builds/sk-xr6.55/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A build whose report the coordinator has already read and reviewed, and which is waiting for a slot to send its fix round, is no longer listed as unreported. Today `go-state.py` lists any in-progress ticket with a current report file and no open pull request, so the stalled-Go stop hook keeps blocking the coordinator's turn end until a round is sent or a pull request published.


## Read first
- `docket show sk-xr6.55` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/go-state.py`: `unreported`, and where `waiting` and slot asks are read.
- `skills/dispatch/go-queue.md`: Slots (the `fix_round` job) and what `unreported` asks the coordinator to do.
- `~/.claude/hooks/stalled-go.py` (read-only): how it uses go-state.
- `docket capacity --help` or the slot commands `go-queue.md` names: how a pending `fix_round` ask is listed.


## Tickets
sk-xr6.55

## Skills
- Use `tdd` at the CLI seam: `test_go_state.py` with the suite's fake docket and hc.
- First test red: an in-progress ticket with a current report and a pending `fix_round` slot ask is absent from `unreported`.


## Decisions already made
- Added 2026-12-21: the stop hook (`~/.claude/hooks/stalled-go.py`, dotfiles, read only) filters go-state's `unreported` with a second `docket capacity --json` read that takes about 10 seconds under load and then times out, leaving the list unfiltered. So the slot-ask rule must live in `go-state.py`'s own `unreported` output, reusing a capacity read go-state already makes if it has one, not adding another. Say in the report whether the hook's own filter is then redundant.
- Reported means the coordinator has acted on the current report: a pending `fix_round` slot ask for the ticket, or a `review.md` (or `review-rN.md`) in the build directory newer than the current report file.
- Use the slot ask as the primary fact. Use the review file's time only if the build directory's files give it reliably; if it would be a guess, ship the slot-ask rule alone and say so.
- A build with a report and neither fact stays listed. Nothing else in go-state's output changes.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/go-state.py`, `test_go_state.py`, and the one line of `go-queue.md` or `SKILL.md` that defines `unreported`.
- **Off limits:** the dotfiles hooks, docket, `launch.py`, `closeout.py`.
- **Sibling builds:** sk-xr6.48 edits instruction kinds in `go-state.py`; keep your diff to `unreported`.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests show both cases and the unchanged case.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.55 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.55-reviewed-not-unreported. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
