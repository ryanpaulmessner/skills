# Brief: sk-czw

## This build
- Ticket: sk-czw
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/czw-tip-merge on feat/sk-czw-tip-merge
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): czw-tip-merge
- Base: 7743fb0fc7b54e3673247f5bd0f3389e5c830a4c
- Report: ~/dev/utils/skills/builds/sk-czw/report.md
- Test-session model: anthropic/claude-opus-5-5

## Goal
(a) The coordinator can bring an open PR up to date with its base in one command: merge the base tip, rerun the gates at the merged head, push. (b) `closeout.py approved` accepts docket's `approval_carried` reason, so the owner's Approve carries across that clean merge, and it explains a `blocked` answer as a refusal with its blockers.


## Read first
- `docket show sk-czw` in the main checkout, including the note with `approval_carried`'s exact shape (docket #420).
- docket's spec `~/dev/utils/docket/docs/specs/merge-strategy.md` (read-only), decisions 11 and 23.
- `skills/dispatch/scripts/closeout.py`: `approved`, `require_approval`, `gate_record`, `require_gates`, the publish merge and `merge_moved_base` (sk-ujc), and how a round is sent to a build (`launch.py round`).
- `.claude/skills/verify-merge-approval/SKILL.md` and its model; this change is its trigger.
- `skills/dispatch/closeout.md` (Close out steps 6-7).


## Tickets
sk-czw

## Skills
`tdd`. Seams:
- tip-merge on a PR whose base moved, with a clean merge and passing gates: one `--no-ff` merge commit with no edits, gates rerun at the merged head, branch pushed.
- On a conflict or a failing gate: merge aborted, nothing pushed, a round sent to the build with git's output or the gate log.
- A PR that's only behind (no conflict and nothing failing) is refused: "only behind; nothing to do".
- `approved`: `approval_carried` at the pinned head with `approved_head` → prints the pinned merge command for the current head. A missing or malformed `approved_head` refuses. `blocked` with `blockers` → refuses, listing each blocker.
- `verify-merge-approval` check and mutants: no rule breaks, every mutant caught. Add mutants for the new reason, such as accepting `approval_carried` without `approved_head`, or at another head.


## Decisions already made
- Name the command `closeout.py tip-merge <ticket>` (or `--pull <url>`, like `approved`).
- The merge is `git merge --no-ff --no-edit <base tip>`. No conflict resolution in the command: on a conflict it aborts and sends a round.
- `approved` trusts docket's verdict for the carry. It checks `approved_head` is 40 hex and the current head is the pinned one, and doesn't recompute the clean-merge chain itself.
- "Only behind" is judged from docket's answer or `gh pr view` mergeStateStatus BEHIND with no failing checks. If neither is clear, refuse with the reason.


## Scope and boundaries
Allowed: `closeout.py` (new tip-merge command, `approved` and `require_approval` for the two reasons), `test_closeout.py`, `closeout.md`, `.claude/skills/verify-merge-approval/`.

Off limits:
- docket, dotfiles hooks (the merge guard). If the guard has to accept `approval_carried` too, report it; dotfiles owns that change.
- Running siblings: sk-mar (closeout.py gates, carry_pass, require_gates: expect a merge there), sk-lnd and sk-uht (launch.py, factory). Keep tip-merge's gate rerun on the shared `gates` path.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and verify-merge-approval check and mutants pass.
- Gates:
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `python3 .claude/skills/verify-merge-approval/mutants.py`
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-czw --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/czw-tip-merge. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
