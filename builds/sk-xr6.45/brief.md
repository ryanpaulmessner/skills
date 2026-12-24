# Brief: sk-xr6.45

## This build
- Ticket: sk-xr6.45
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.45-answerer-result on feat/sk-xr6.45-answerer-result
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.45-answerer-result
- Base: 2ba46a23dd4509f22770ec01a303281c872fe6dd
- Report: ~/dev/utils/skills/builds/sk-xr6.45/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The factory runner can tell what an answerer worker did: answered the build's question from a cited source, or filed a docket question for the owner. Today `factory/workers/answerer/worker.md` tells the worker to write a cited answer or a filed question ID but gives no field layout, and `validate_result.py` has only `verdict` and `recovery` modes. Foreman keeps runner rows 15 and 16 unavailable until this lands.


## Read first
- `docket show sk-xr6.45` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.8/report.md`: "What blocks the build" item 1 and "Contracts checked" (read-only; it shows what the runner can read and what docket question JSON looks like).
- `factory/workers/answerer/worker.md`, and the verdict and recovery worker files for the existing result formats.
- `skills/dispatch/scripts/validate_result.py` and its tests (introduced by sk-xr6.16).
- `docs/specs/factory-runner.md`: rows 14 to 16 and the decision that defines worker result files.


## Tickets
sk-xr6.45

## Skills
- Use `tdd` at the CLI seam: `validate_result.py answerer <file>`.
- First test red: a cited-answer result and a filed-question result are both accepted; a result that is neither, or both, is refused with a message naming the missing field.
- Use `writing-for-agents` for the worker file edit.


## Decisions already made
- Follow the shape of the verdict and recovery result formats (same file type, same strictness about extra fields); do not invent a second style.
- The result names exactly one outcome: an answer with its citation, or a docket question ID. The validator checks shape only; it does not call docket.
- Foreman's runner is not changed here. Report the exact final format, with one example of each outcome, so foreman can take it at a pin bump.

- Foreman's requested shape (a request, not yet built anywhere): either `{outcome: answered, answer: <nonblank text>, citation: <nonblank source reference>}` or `{outcome: owner, question_id: <docket question ID>}`. Start from it; depart only where the existing verdict and recovery formats require, and say so in the report.
- When it must ask the owner, the answerer files a text-kind docket question, so docket returns `answer.write` for the runner to relay. Say this in the worker file.

## Scope and boundaries
- **Allowed:** `factory/workers/answerer/worker.md`, `skills/dispatch/scripts/validate_result.py`, its tests, and the lines of `docs/specs/factory-runner.md` that describe the answerer result.
- **Off limits:** the verdict and recovery formats, `launch.py`, `closeout.py`, the foreman checkout (read only).
- **Sibling builds:** sk-xr6.47 adds runner lines to `loop_record.py` and may touch the same spec file; keep spec edits to the answerer result. sk-xr6.42 and sk-xr6.44 are in `closeout.py` and `launch.py`.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- `validate_result.py answerer` accepts both outcomes and refuses anything else, shown by CLI tests.
- The worker file states the format; the report gives the exact format and two examples for foreman.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.45 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.45-answerer-result. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
