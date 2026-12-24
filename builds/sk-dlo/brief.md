# Brief: sk-dlo

## This build
- Ticket: sk-dlo
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/dlo-build-names on feat/sk-dlo-build-names
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): dlo-build-names
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-dlo/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Every new build in every project is named `<ticket id>-<slug>`, for example `docket-xg4.29-footer` or `sk-xr6.22-reuse-receipt`. Then you can tell the project and the ticket from the Herdr sidebar. This is the owner's answer to sk-q-db44bdb71e7af25f. Running builds keep their names.


## Read first
- `docket show sk-dlo` in the main checkout, including its notes.
- `skills/dispatch/scripts/launch.py`:
  - prepare's name check (around line 895, "expected a kebab-case build name")
  - where the name becomes the worktree folder, the terminal name and the herdr.space label
  - `go --name`
- `skills/dispatch/launch.md` and the dispatch `SKILL.md`, wherever they tell a coordinator how to name a build.
- `hc --skill`: what characters Herdr allows in a terminal name and a label value. Probe with a throwaway terminal, and remove it.


## Tickets
sk-dlo

## Skills
- Use `tdd` at the `launch.py` CLI (prepare and go).
- These names are accepted: `sk-xr6.32-hc-contract`, `docket-xg4.29-footer`, `sk-dlo-build-names`.
- These names are refused, with a message that states the pattern and an example built from the ticket:
  - a name without the ticket id
  - a name whose id is a different ticket's
  - a free nickname
- A name that's a bare id, with no slug, follows whatever you decide. Justify the choice.
- The worktree folder, the terminal name and the space label all carry the full name. Use a real git worktree in the tests.


## Decisions already made
- The pattern is `<ticket id>-<slug>`, and the id keeps its dot. Allow dots in the id part only. If Herdr, git or the filesystem can't take a dot somewhere, report that instead of mapping it silently.
- Running builds and the coordinator and chat tab names don't change.
- The build tab title, which is `1` today, can stay. If it's trivial and the probe shows it's settable, it can also use the name. Say which you chose.


## Scope and boundaries
- **Allowed:** `launch.py`, its tests, `launch.md`, and the dispatch `SKILL.md` naming lines.
- **Sibling work:** these builds touch `launch.py` and `closeout.py`, so keep your diff narrow:
  - sk-xr6.33 (building)
  - sk-xr6.35 (building)
  - sk-zss.2 (waiting to publish)
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- `launch.md` states the pattern with two examples.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-dlo --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/dlo-build-names. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
