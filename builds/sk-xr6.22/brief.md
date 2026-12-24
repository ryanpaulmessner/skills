# Brief: sk-xr6.22

## This build
- Ticket: sk-xr6.22
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-22-reuse-receipt on fix/sk-xr6.22-reuse-receipt
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-22-reuse-receipt
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-xr6.22/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When publish reuses a builder's gate receipt, `approved` and `regate` accept the receipt it writes, and print the merge command at the approved head. Today a reuse with a no-op base merge writes `tested` but no `documents`, and both refuse with "invalid gates or changed head".


## Read first
- `docket show sk-xr6.22` in the main checkout. The case is foreman fm-0v5.1 PR 3: tested f6713c6, tip 962e09c.
- `skills/dispatch/scripts/closeout.py`:
  - publish's receipt reuse (around lines 540 and 835–860)
  - `gate_record` (around line 1070)
  - `require_gates`
  - the documents commit and how it records the paths it touched
- `docs/specs/merge-types.md` decision 10, and the sk-mar change (PR 241) that let a reused pass differ only at the exact recorded document paths.
- `.claude/skills/verify-merge-approval/` (the `ExactGates` rule), with `check.py` and `mutants.py`.


## Tickets
sk-xr6.22

## Skills
`tdd` at the CLI, with a fake docket and gh and real git:
- A builder receipt at tip T, a no-op base merge, then publish's documents commit D: publish records the reuse so that `approved --pull` prints the pinned merge at D, and `regate` accepts it.
- The same reuse with a moved base: today's behaviour, gates rerun.
- A receipt whose tree differs from D outside the documents commit's exact paths is still refused.
- A receipt with `tested` and no `documents` (the fm-0v5.1 shape) gets a clear refusal message telling the coordinator what to rerun. Don't accept it silently.

Then run the verify-merge-approval check and mutants. If `ExactGates` needs the no-op-merge case, model it.


## Decisions already made
- Always record `documents` when `tested` differs from the tip. That means the exact paths of publish's documents commit, even when the base merge was a no-op.
- Keep the rule: a reused pass may differ from the tested tree only at those exact paths.


## Scope and boundaries
Allowed: `closeout.py` (publish's reuse, `gate_record`, `require_gates`), `test_closeout.py`, and the verify-merge-approval model, check and mutants if `ExactGates` needs it.

Off limits: docket, and the dotfiles merge hook.

Running siblings that also touch `closeout.py`:
- sk-c5p (waiting)
- sk-czw and sk-1fi (republishing)

Main fails two tests until PR 269 (sk-xr6.24) merges: `test_model_fallback…without_x_house_models_block` and `test_closeout…declared_scores_from_the_first_publish`. If your gates still hit them, cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`), which carries the exact fix.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `python3 .claude/skills/verify-merge-approval/mutants.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.22 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-22-reuse-receipt. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
