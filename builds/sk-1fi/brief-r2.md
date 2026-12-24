# Brief: sk-1fi

## This build
- Ticket: sk-1fi
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/1fi-research-retire on fix/sk-1fi-research-retire
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): 1fi-research-retire
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-1fi/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After a research build sends its results for the owner's review (`docket review report`), the coordinator can remove the build's terminal, worktree and branch without closing the ticket. Docket keeps the ticket open until the owner accepts.


## This round
Merge round, no review findings yet. Pull request 263 is open and conflicts with main, and this build was never reviewed; a new coordinator (t5c8) now owns it. sk-xr6.21 is built on this branch and waits for 263 to merge. Bring the branch up to date with local main (6538341 or later) and make the suite pass on the merged head.

- `git merge main` conflicts in `skills/dispatch/closeout.md` and `skills/dispatch/scripts/closeout.py`.
- Main changed `retire` heavily since this branch was cut. Keep each of these exactly as main has it and fit `retire --review` around them: abandon-retire and the runner's retire result (sk-xr6.46), `--keep … --waits-on` holds, design-round retire logging `prepare -> end` (sk-xr6.57), typed owner facts (sk-xr6.59), gate groups that stop when the caller dies (sk-xr6.40), and the main checkout lock wait (sk-xr6.61). Also `publish` absorbing base moves (sk-xr6.62, may land first).
- Keep the **Research results** section in `closeout.md` and main's additions to the same file.
- Do not drop either side's tests. Where a test from one side contradicts the other's behaviour, stop and report it instead of choosing.
- Keep the diff to what the merge needs.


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
- The merge is committed, the worktree is clean, and these gates pass on the merged head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- Run the gates once on the merged head and report; do not chase later tip moves.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-1fi --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/1fi-research-retire. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
