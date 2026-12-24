# Brief: sk-zss.6

## This build
- Ticket: sk-zss.6
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-zss.6-publish-review-fail-closed on fix/sk-zss.6-publish-review-fail-closed
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-zss.6-publish-fail-closed
- Base: 07ac1ce87acdef92ee3ef9590092029100a8d27b
- Report: ~/dev/utils/skills/builds/sk-zss.6/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`closeout.py publish` never logs review stages for a review that did not run. Today it reads docket's review routing only after the gates pass (`review_not_required()`, called in `gates`). If the routing changed since the runner chose the skip-review path and started the pull request writer, publish writes the ordinary `build -> review -> publish` rows with no reviewer having run. After this change publish stops with a clear reason instead, and the runner table has a path back to review.


## Read first
- `docket show sk-zss.6` and `docket show sk-zss.4` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `review_not_required` and its one call in `gates`; `launch.py` `factory_step` and `_steps_after` (`skip_review`).
- `docs/specs/factory-runner.md` and `factory/factory.yaml` x-runner: the two skip-review rows added by sk-zss.4, and `writing_pr`.
- `~/dev/utils/foreman/builds/fm-0v5.19/report.md` if it exists (read-only): what foreman's runner rechecks before publish.
- `.claude/skills/verify-factory-stage-log/SKILL.md`.


## Tickets
sk-zss.6

## Skills
- Use `tdd` at the CLI seam: `test_closeout.py` with its fake docket (`REVIEW_ROUTING`).
- First test red: a build whose log has no review pass at this head, with routing that says review is needed, publishes: expect a refusal naming the missing review and no `build -> review` or `review -> publish` row.
- Use the repo skill `verify-factory-stage-log` before committing.


## Decisions already made
- Fail closed: publish writes `review` stages only when the build's log shows a review at this head (the path `review-start` and a recorded pass already leave). With no review on record and routing that requires one, or a failed routing read, publish refuses before pushing and says to run review.
- A production build that was reviewed publishes exactly as today.
- The runner table gains a row from `writing_pr` back to `reviewing` for "routing now requires review", for both skip rows.
- Docket's routing rule is unchanged.


## Scope and boundaries
- **Allowed:** `closeout.py` (`review_not_required`, its call site and the refusal), `launch.py` only if `_steps_after` must refuse, their tests, the skip rows and the new row in `factory/factory.yaml` and `docs/specs/factory-runner.md`, the stage-log model if the edge set changes.
- **Off limits:** docket, the foreman checkout (read only), `closeout.py approved`.
- **Sibling builds** touching `closeout.py` or the runner table: sk-xr6.46 (retire, row 34), sk-xr6.48 (rows 34 to 39), sk-xr6.54 (`approved`), sk-xr6.50 (rows 6 to 9), sk-xr6.51 (rows 22, 31).
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI tests above pass and a reviewed production publish is unchanged.
- The report gives foreman the refusal text, exit code and the new row.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.6 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-zss.6-publish-review-fail-closed. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
