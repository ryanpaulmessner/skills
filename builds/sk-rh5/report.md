# sk-rh5 report: build briefs stop only processes by recorded PID

Status: complete. Branch `fix/sk-rh5-pid-kill`, commit `9a3b308`.

## What changed

- `skills/dispatch/brief-template.md`: one new standing-rule line directly under the terminal rule:
  "Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run."
- `skills/dispatch/scripts/test_launch.py`: new `test_brief_stops_only_own_processes_by_pid`. It renders a brief through `prepare()` and asserts the exact line is present as a whole line of the brief.

No guard change (dotfiles `block-dangerous-shell.sh` and `pi/house-guard/` untouched). No ticket status changes. No child sessions started. No processes started or stopped.

## Evidence

- TDD: the new test failed before the template edit (`FAILED (failures=1)`), passed after (`OK`).
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 699 tests, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 699 tests, OK.
- Template is rendered with `str.format`; the added line has no braces, so rendering is unaffected.

## Review notes

- Standards: wording follows the surrounding terse imperative style; placed beside the terminal rule it extends. OK.
- Spec: satisfies the ticket's "Touches" (one line in the template, test that the rendered brief contains it). The optional house-guard refusal was not taken (see below). OK.
- Risk: no persistence, wire format, public API, shared config or concurrency change beyond the rendered brief text. Existing brief tests still pass. OK.
- Open findings: none.
- Unverified: nothing that changes behaviour; the line is guidance to agents, not enforcement.

## Remaining work

- Coordinator to route the dotfiles ticket below (guard is dotfiles' `block-dangerous-shell.sh`, shared with pi house-guard).
- Untracked `.pi/` in the worktree is the design-pack directory from the existing setup, not part of this change; not committed.

## Draft dotfiles ticket (for coordinator to file)

Title: Refuse `pkill -f` and `killall` in block-dangerous-shell.sh

Body: A build session ran `pkill -f` with a broad pattern; the pattern matched its own shell (exit 143) and could have killed a coordinator gate run (closeout.py gate sk-sij) running at the same time. Briefs now say to stop only processes by recorded PID (skills sk-rh5), but nothing enforces it. Refuse `pkill -f` and `killall` in `block-dangerous-shell.sh`, which pi house-guard also runs. Test: refuses `pkill -f closeout` and `killall node`; allows `kill <pid>`.

## Try it

Not user-facing; no preview, browser checks or walkthrough.

## Gates

Recorded with closeout.py at HEAD `9a3b308` (run in ~/dev/utils/rh5-pid-kill):

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Result: `check_gate sk-rh5: ok`, `gates fix/sk-rh5-pid-kill: ok`.

## Terminals

No `hc` sessions started by this build; nothing to `hc kill`.
