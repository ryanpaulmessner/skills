# Brief: sk-d0k

## This build
- Ticket: sk-d0k
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/d0k-hc-contract on feat/sk-d0k-hc-contract
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): d0k-hc-contract
- Base: 7743fb0fc7b54e3673247f5bd0f3389e5c830a4c
- Report: ~/dev/utils/skills/builds/sk-d0k/report.md
- Test-session model: anthropic/claude-haiku-5-5

## Goal
Dispatch pins the Herdr (`hc`) version it was tested with, and a short live contract check proves the hc calls dispatch depends on still work: start a labelled terminal, send, read, wait, find it by label, end it. Coordinator start warns on an untested version and says how to run the check.


## Read first
- `docket show sk-d0k` in the main checkout, and `notes/2026-12-19-research-agent-stack-landscape.md` item 2.
- `hc --skill`, `hc --version` (0.1.23 on this machine), and `hc run --help`, `hc send --help`, `hc read --help`, `hc wait --help`, `hc ls --help`, `hc kill --help`.
- Every hc call dispatch makes: `rg -n "'hc'," skills/dispatch/scripts/*.py` (excluding tests), so the check covers the calls that matter.
- `skills/dispatch/scripts/coordinator-start*` (whatever the `coordinator-start` command runs).


## Tickets
sk-d0k

## Skills
`tdd`. Seams:
- The contract check against a fake hc where every call answers as 0.1.23 does: passes. A fake with one call broken (say `hc ls --label` returning the wrong shape): fails, naming that call.
- Coordinator start with `hc --version` equal to the pin: silent. With another version: one warning line naming the untested version and the check command.
- A live run of the check on this machine passes in under a minute and leaves no terminals behind (`hc ls --all --label scratch=1` shows none of its own afterwards). Paste the output.


## Decisions already made
- The pin lives in one place in dispatch (for example a constant or a line in `factory/factory.yaml` `x-house`, whichever the dispatch scripts already read config from). Bump it only after the check passes.
- The check script is `skills/dispatch/scripts/hc-contract.py`. It runs a throwaway `sh` or `cat` terminal labelled `scratch=1` and `ticket=sk-d0k-check`, and always kills it, even on failure.
- Coordinator start warns and doesn't refuse.
- The Herdr upgrade step in dotfiles gets its line from dotfiles: report what it should run, and don't edit dotfiles.


## Scope and boundaries
Allowed: `skills/dispatch/scripts/hc-contract.py` and its test, the coordinator start script and its test, the pin's home, `skills/dispatch/SKILL.md` or `recovery.md` (one line on running the check after an upgrade).

Off limits:
- dotfiles, Herdr itself.
- Running siblings: sk-mar (closeout.py), sk-lnd (dispatch refused-question path), sk-uht (factory.yaml approval gates, launch.py design pick). If the pin goes in factory.yaml, use a new `x-house` key.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and the live check passes with no terminals left behind.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-d0k --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/d0k-hc-contract. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
