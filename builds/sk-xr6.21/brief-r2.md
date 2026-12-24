# Brief: sk-xr6.21

## This build
- Ticket: sk-xr6.21
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/xr6-21-research-edge on feat/sk-xr6.21-research-edge
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-21-research-edge
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-xr6.21/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After the owner accepts a research build's results, its stage log ends on the factory graph: review → close-out → end, with no step off the graph. Owner's pick A on sk-xr6.18 (question sk-q-6654e51cfa577617).


## This round
Merge round. This branch was built on sk-1fi's branch, which has now merged to main (PR 263, 26333a0), so the hold is released. Main has moved a long way since: twelve PRs merged today, several in the stage-log model, `launch.py` and `closeout.py` retire. The coordinator (t5c8) has not reviewed this build yet; review follows this round's report.

- Merge local main (39de35c or later). It conflicts in the stage-log model files (`FactoryStageLog.tla`, `SKILL.md`, `mutants.py`), `scripts/test_check_factory.py`, `closeout.py`, `launch.py` and `test_closeout.py`.
- Keep everything main has, including `retire --review` (sk-1fi), `--spec-epic` is not on main yet (open PR 323; don't take it), the `after-pick round` model row and its mutant (sk-xr6.68), the publish review guard work is not on main yet (PR 320; don't take it), and the pull pin on the publish row (sk-xr6.38). Fit the research `review -> close-out` edge and its accepted-research end on top.
- `b9dff3a` (sk-xr6.24's test fixes) may already be on main; drop it if so and say so.
- Do not drop either side's tests. Where a test from one side contradicts the other's behaviour, stop and report it instead of choosing.
- Keep the diff to what the merge needs, and update the report's changed/evidence sections for the merged head.


## Read first
- `docket show sk-xr6.21` and `docket show sk-xr6.18` in the main checkout.
- sk-1fi's work, which is not merged yet: PR 263, local branch `fix/sk-1fi-research-retire` (cfca11f). It adds `retire --review` for research tickets and the **Research results** section in `skills/dispatch/closeout.md`. Your change builds on it, so first run `git merge fix/sk-1fi-research-retire` into your branch as its own commit. Main may move again before that PR merges; the coordinator handles that.
- `factory/factory.yaml`: stages, edges and the `x-house` blocks.
- `scripts/check_factory.py` and its test.
- `.claude/skills/verify-factory-stage-log/`: the model, `check.py` and `mutants.py`.
- In `launch.py`: `FACTORY_STEPS` and `factory_step`. In `loop_record.py`: the stage-log checks.


## Tickets
sk-xr6.21

## Skills
Use `tdd` at the CLI, with a fake docket and real git, and run `verify-factory-stage-log` before committing.
- A research ticket retired after Accept logs review → close-out → end, and every step is allowed.
- A code ticket can't take review → close-out: either `check_factory` refuses it or the stage log calls the step off-graph.
- `check_factory` refuses a malformed research condition.


## Decisions already made
- The edge exists only for research tickets, as an `x-house` condition the checker validates.
- Docket's review is unchanged.


## Scope and boundaries
**Allowed:**
- `factory/factory.yaml`
- `scripts/check_factory.py` and `scripts/test_check_factory.py`
- the verify-factory-stage-log model, check and mutants
- `launch.py` `FACTORY_STEPS`
- `closeout.py` retire for research tickets, and its tests
- `closeout.md` Research results

**Off limits:**
- the code-build path
- docket

**Siblings running now:**
- sk-c5p (t3ty)
- sk-xr6.22 (t3sc), which touches `closeout.py`
- sk-czw, sk-cez, sk-tyn, sk-e7g, sk-0kq.8 and sk-xr6.15, which are publishing

Expect small conflicts in `closeout.py`; the coordinator resolves them at publish.

**Broken on main:** two tests fail until PR 269 (sk-xr6.24) merges:
- `test_model_fallback…without_x_house_models_block`
- `test_closeout…declared_scores_from_the_first_publish`

Before you record gates, cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit.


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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.21 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-21-research-edge. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
