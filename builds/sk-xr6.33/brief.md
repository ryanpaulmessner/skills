# Brief: sk-xr6.33

## This build
- Ticket: sk-xr6.33
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-33-after-pick on fix/sk-xr6.33-after-pick
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-33-after-pick
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.33/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After the owner picks a design, the after-pick build launches even if the design round was never retired. No coordinator clears a worktree or renames a branch by hand. The trigger: docket-5de. The design round wasn't retired while its question was open. After the pick, `retire --design-round` refused with "missing open design question", and `launch.py go` refused with "inspect existing build". Six more docket rounds are stuck the same way.


## Read first
- `docket show sk-xr6.33` in the main checkout.
- `skills/dispatch/scripts/closeout.py` retire: the `--design-round` path and its keep rules (live terminal, dirty tree).
- `skills/dispatch/scripts/launch.py` go: the "inspect existing build" refusal and the `after_pick` grant job.
- `skills/dispatch/closeout.md` and `skills/dispatch/launch.md`: design rounds.
- `factory/factory.yaml`: the design stages. If stages or edges change, use the `verify-factory-stage-log` skill.
- `docket question show --help` and `docket capacity --help`: the answered-question and after_pick fields. Probe them on a scratch copy; never answer a real question.


## Tickets
sk-xr6.33

## Skills
- Use `tdd`.
- CLI tests with real git and fake docket and hc. A never-retired design round whose question is answered goes from pick to a running build with the documented commands.
- These are refused, each with a reason:
  - a dirty prototype worktree
  - a prototype worktree with a live terminal
- The prototype branch survives as `archive/<branch>`. Never use `branch -D`: the hooks block it, and the ticket says archive, never delete.


## Decisions already made
- `retire --design-round` also accepts an answered design question, under the same keep rules.
- For `launch.py go` on an `after_pick` grant, pick one and justify it in the report:
  - retire the finished design round itself, through the same retire path, or
  - refuse, naming the exact retire command.
- Docket's question model doesn't change.


## Scope and boundaries
- **Allowed:** `closeout.py`, `launch.py`, their tests, `closeout.md` and `launch.md`. `factory/factory.yaml` only if the stage graph must change.
- **Sibling work:** these PRs touch `closeout.py` and `launch.py`, so keep your diff narrow:
  - sk-c5p, publishing
  - sk-xr6.25, publishing
  - sk-zss.2, reviewed and waiting to publish
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- `closeout.md` and `launch.md` give the after-pick command or commands.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.33 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-33-after-pick. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
