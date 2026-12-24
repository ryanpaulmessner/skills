# Brief: sk-1fi

## This build
- Ticket: sk-1fi
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/1fi-research-retire on fix/sk-1fi-research-retire
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): 1fi-research-retire
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-1fi/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After a research build sends its results for the owner's review (`docket review report`), the coordinator can remove the build's terminal, worktree and branch without closing the ticket. Docket keeps the ticket open until the owner accepts.


## Read first
- `docket show sk-1fi` in the main checkout.
- `docket review --help` and `docket question show --help`: how to see a ticket's open review question.
- `skills/dispatch/closeout.md`: step 8 and **Research results**, from sk-a8h, PR 242, in review. If it has merged, merge main; otherwise read it on `feat/sk-a8h-research-review`.
- `skills/dispatch/scripts/closeout.py` retire: `--close` and `--keep` with `--step`, `--question` or `--waits-on`, and its cleanup steps.


## Tickets
sk-1fi

## Skills
`tdd`, with a fake docket. Choose the form: either a new `--keep` reason (for example `--keep '<reason>' --review`) or retire detecting the open review question. Explain the choice in the report.
- A research ticket with an open review question retires without `--close`. Its terminal, worktree and branch are gone. The ticket stays open, with its notes, and no extra hold or question is added.
- `retire --close` on it still stops with docket's refusal, unchanged.
- A ticket with no open review question can't use the new form. Retire says why.
- The stage log ends the build as other retires do, with one close-out → end row (sk-xr6.17, in review).


## Decisions already made
- The review question is the ask. The new form never files another ask or an owner hold (house rule: one ask, one record).
- After the owner accepts, docket closes the ticket. Nothing in skills closes it.


## Scope and boundaries
Allowed: `closeout.py` retire, its tests, and `closeout.md` (step 8 and Research results).

Off limits: docket, and publish.

Running siblings, expect merges in `closeout.py`:
- sk-zss.3 (check entries)
- sk-xr6.17 (end row, publishing)
- sk-s7s, sk-qpu


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-1fi --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/1fi-research-retire. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
