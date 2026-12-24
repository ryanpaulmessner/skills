# Brief: sk-xr6.86

## This build
- Ticket: sk-xr6.86
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.86-created-order on fix/sk-xr6.86-created-order
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.86-created-order
- Base: 9f532f24e527a72b6d50d1e93d2c42bb62af9f98
- Report: ~/dev/utils/skills/builds/sk-xr6.86/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`instruct.py status <ticket> --json` lets a reader tell whether a resume was created after its stop finished. Today each row's `order` is the index of its latest note, so a resume created after its stop's done outcome and one created before it print byte-identical JSON (found 2026-12-22 by foreman's fm-0v5.23; probe output in `~/dev/utils/foreman/builds/fm-0v5.23/report.md`, read-only). Foreman's owner-resume guard (fm-0v5.20) needs the resume's creation note to come after the stop's latest note.


## Read first
- `docket show sk-xr6.86` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/instruct.py`: `ticket_status`, `notes`, the instruction dataclass (`order`), `NOTE`.
- `skills/dispatch/scripts/test_instruct.py`: the `status --json` tests from sk-xr6.80.


## Tickets
sk-xr6.86

## Skills
- Use `tdd` at the CLI seam with the fake docket the instruct tests use.
- First test red: stop, stop done, resume versus stop, resume, stop done print the same JSON.


## Decisions already made
- Each row gains `created_order`: the zero-based index of its creation note, in the same note numbering as `order`. `order` is unchanged. Rows stay in creation order.
- Document `created_order` in the module docstring beside the other fields.
- Read-only; no other output changes.


## Scope and boundaries
- **Allowed:** `instruct.py`, `test_instruct.py`.
- **Off limits:** everything else.
- **Sibling work:** sk-xr6.65 (queued to publish) adds `abandon-outcome` and `pending_abandons` to `instruct.py`; sk-xr6.85 is building in other files. Keep your diff to `ticket_status` and the dataclass.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests: the two orderings above print different JSON, with `resume.created_order > stop.order` after and `<` before; existing `status --json` tests pass with the new field.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.86 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.86-created-order. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
