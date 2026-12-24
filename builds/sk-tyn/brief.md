# Brief: sk-tyn

## This build
- Ticket: sk-tyn
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/tyn-sendback-read on fix/sk-tyn-sendback-read
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): tyn-sendback-read
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-tyn/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After the owner sends research back with comments, the coordinator's wake (`go-state.py`) shows a fix round to send, not an old report waiting for review.


## Read first
- `docket show sk-tyn` in the main checkout.
- `skills/dispatch/scripts/go-state.py`: the `unreported` read, on both the stalled-board path and the legacy path.
- sk-a8h's research flow (PR 242, branch `feat/sk-a8h-research-review`): `closeout.md` **Research results**.
- Docket's source at `~/dev/utils/docket`, read-only: what `docket stalled --json` and `docket ready --go --json` report for an in-progress ticket whose review question was answered "send back". Find the code path and any tests that pin its JSON.


## Tickets
sk-tyn

## Skills
`diagnosing-bugs`, then `tdd`. Establish from docket's code and tests the exact JSON shape for a sent-back research ticket, on the stalled board and on the legacy path. No owner can answer in a build, so derive the shape from the code. If docket's tests make it easy, build a scratch docket repo instead.
- Write a `test_go_state.py` case with that shape on each path. It should show the ticket as a send-back to act on, not `unreported`.
- If the stalled board already accounts for it, keep that test as proof. Fix the legacy path only if it's wrong.
- If nothing is wrong on either path, report that with the evidence. Adding only the tests is a fine outcome.


## Decisions already made
- Read docket, but change nothing in it. If docket's JSON is missing something go-state needs, report it for docket's coordinator.
- No owner step to stage a real send-back.


## Scope and boundaries
Allowed: `go-state.py`, `test_go_state.py`.

Off limits: docket.

Running and in-review siblings:
- sk-qpu (PR, adds `prepared` to go-state's slot-wait rows): expect a small merge
- sk-1fi (research retire)


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests pin the sent-back shape on both paths, with a fix if one was needed.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-tyn --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/tyn-sendback-read. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
