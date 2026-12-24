# Brief: sk-c5p

## This build
- Ticket: sk-c5p
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/c5p-blocked-publish on fix/sk-c5p-blocked-publish
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): c5p-blocked-publish
- Base: 3691102b10ef62e909077265bbf85933771043df
- Report: ~/dev/utils/skills/builds/sk-c5p/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Publishing a build whose ticket still has an open blocker opens its pull request and finishes with exit 0, instead of failing at the last step. The ticket waits for its blocker before merge, which docket already enforces.


## Read first
- `docket show sk-c5p` in the main checkout. The case is docket-bzn and docket #423.
- `skills/dispatch/scripts/closeout.py`: publish's `pull_request` step and the review hold it places (`docket hold … --waits-on <url>`).
- `docket hold --help`, and `docket show <id> --json` for how a ticket's open blockers appear.
- `skills/dispatch/closeout.md` step 6.


## Tickets
sk-c5p

## Skills
`tdd`, with a fake docket:
- Publishing a ticket with an open blocker opens the pull request, skips the hold, exits 0, and prints one line saying the pull request is the ask and the ticket waits on its blocker.
- An unblocked ticket still gets the hold, as today.
- Any other hold refusal still fails the step.


## Decisions already made
- Decide from docket's ticket JSON (open blockers), before calling hold. Don't match the refusal text.
- Add one line to `closeout.md` step 6.


## Scope and boundaries
Allowed: `closeout.py` (the `pull_request` step), `test_closeout.py`, `closeout.md`.

Off limits: docket's hold rules, and the merge-order check.

Running siblings that also touch `closeout.py` (expect small merges):
- sk-xr6.22 (gate receipt), sk-zss.3
- sk-czw, sk-1fi (republishing)


- Main fails two tests until PR 269 (sk-xr6.24) merges: `test_model_fallback…without_x_house_models_block` and `test_closeout…declared_scores_from_the_first_publish`. Before recording gates, cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit. `verify-merge-approval/mutants.py` isn't one of your gates.

## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-c5p --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/c5p-blocked-publish. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
