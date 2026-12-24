# Brief: sk-xr6.35

## This build
- Ticket: sk-xr6.35
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/xr6-35-spec-epic-retire on fix/sk-xr6.35-spec-epic-retire
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-35-spec-epic-retire
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.35/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After a spec PR merges, `closeout.py retire` retires its build cleanly even when `to-tickets` has turned the spec ticket into the epic. The worktree, merged branch and terminal are gone, the stage log ends on the graph, and the epic stays open for its children, with no hold.

The trigger was docket-p9m.19. `retire T --keep R --waits-on CHILD` failed, because docket refuses a hold on an epic. `--close` would close the epic. The coordinator cleaned up by hand.


## This round
Merge round. The coordinator (t5c8) read your report and the diff: `retire --spec-epic` as built is the right shape, with no review findings so far. The branch was cut at 498a41f and now conflicts with main; there is no PR yet. Bring it up to date with local main (6538341 or later) and make the suite pass on the merged head.

- `git merge main` conflicts in `skills/dispatch/closeout.md` and `skills/dispatch/scripts/closeout.py`.
- Main changed `retire` heavily since this branch was cut. Keep each of these exactly as main has it and fit `--spec-epic` around them: abandon-retire and the runner's retire result (sk-xr6.46), `--keep … --waits-on` holds, design-round retire logging `prepare -> end` (sk-xr6.57), typed owner facts (sk-xr6.59), supervised gate groups (sk-xr6.40), the main checkout lock wait (sk-xr6.61) and publish absorbing base moves (sk-xr6.62).
- Open PRs also add retire modes beside yours: sk-1fi `--review` (PR 263), sk-xr6.67 abandon of a closed PR (PR 314) and sk-6us's live-terminal refusal (PR 319). Don't take their code; keep `--spec-epic` a separate mode in the same `reason` group so the later merges stay mechanical.
- Do not drop either side's tests. Where a test from one side contradicts the other's behaviour, stop and report it instead of choosing.
- Keep the diff to what the merge needs.


## Read first
- `docket show sk-xr6.35` in the main checkout.
- `skills/dispatch/scripts/closeout.py`: retire, including `--keep`, `--waits-on`, `--close`, `--design-round` and the stage-log end.
- `skills/dispatch/closeout.md`: the spec close-out step.
- `factory/factory.yaml`: how a spec build ends. If stages or edges change, use the `verify-factory-stage-log` skill.
- `docket show --help`, `docket hold --help`: probe what type and children fields `show --json` gives for an epic, on a scratch docket repo. Never touch real tickets.


## Tickets
sk-xr6.35

## Skills
- Use `tdd`. CLI tests with real git and fake docket and hc:
  - A spec build whose ticket is now an epic with open children retires. Its worktree and merged branch are gone, the epic is still open with no hold, and the stage log ends on the graph.
  - A code ticket's retire is unchanged.
  - An epic whose children did not come from this build's spec takes the path you pick. Show it.


## Decisions already made
- Detect the epic from docket's type and children, or use an explicit flag. Pick one and justify it in the report.
- Docket's hold rules don't change.
- Delete merged branches with `-d`, never `-D`.


## Scope and boundaries
- **Allowed:** `closeout.py`, its tests and `closeout.md`. `factory/factory.yaml` only if the graph must change.
- **Sibling work** touches `closeout.py`, so keep your diff narrow:
  - sk-c5p (PR 279, awaiting approval)
  - sk-zss.2 (waiting to publish)
  - sk-xr6.33 (building: `retire --design-round`)
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.35 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-35-spec-epic-retire. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
