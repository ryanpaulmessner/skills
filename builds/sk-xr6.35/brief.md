# Brief: sk-xr6.35

## This build
- Ticket: sk-xr6.35
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-35-spec-epic-retire on fix/sk-xr6.35-spec-epic-retire
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-35-spec-epic-retire
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.35/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After a spec PR merges, `closeout.py retire` retires its build cleanly even when `to-tickets` has turned the spec ticket into the epic. The worktree, merged branch and terminal are gone, the stage log ends on the graph, and the epic stays open for its children, with no hold.

The trigger was docket-p9m.19. `retire T --keep R --waits-on CHILD` failed, because docket refuses a hold on an epic. `--close` would close the epic. The coordinator cleaned up by hand.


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
- The tests above pass.
- `closeout.md`'s spec close-out step names the command.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.35 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-35-spec-epic-retire. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
