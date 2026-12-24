# Brief: sk-xr6.16

## This build
- Ticket: sk-xr6.16
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-16-workers on feat/sk-xr6.16-workers
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-16-workers
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-xr6.16/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Every agent the runner starts is a factory worker: its file sets harness, model, reasoning level and timeout, so a model change is a one-line edit. `launch.py worker <worker> <ticket>` starts any of them. The verdict and recovery result shapes have a validator.


## Read first
- `docket show sk-xr6.16` in the main checkout.
- `docs/specs/factory-runner.md`: decisions 10, 17, 18, 21, 22 and 37, and acceptance 16.
- `factory/factory.yaml` workers.
- `factory/workers/builder/worker.md` and `factory/workers/coordinator/`: the existing worker file shape, including `harness.reasoningLevel` if present.
- The OFS worker schema used by `scripts/check_factory_schema.py`.
- `skills/dispatch/scripts/launch.py`: how a builder launches, with model, harness, labels and the guard.
- `model_fallback.py`.


## Tickets
sk-xr6.16

## Skills
`tdd`. Seams:
- `check_factory` accepts the seven new worker files, and refuses one missing harness, model or reasoning level.
- `launch.py worker reviewer sk-x --round 2` (in a test with a fake hc) runs `hc run` with:
  - the worker file's harness and model in argv
  - labels `ticket`, `runner.worker` and `runner.round`
  - the caller as parent

  It sends the worker prompt first.
- Changing the model line in a worker file changes the next argv and nothing else (acceptance 16).
- `validate_result.py verdict <file>` accepts a good pass, findings or sent-back verdict, and refuses each of:
  - findings with no critical or important finding
  - a head that isn't 40 hex
  - sent-back without reasons
  - an unknown axis

  `validate_result.py recovery <file>` takes the same kind of cases for decision 22.


## Decisions already made
- The workers are: reviewer (strong: pi with a strong model at high reasoning, decision 37), briefer (strong), writer (cheap), answerer (strong), recovery (strong), follow-up (strong) and presenter (cheap).
- Map "strong" and "cheap" to today's model map (`models.md`): strong is the house complex model, and cheap is the default builder model. Write the concrete model IDs in each file; the fallback still applies at launch.
- Agent timeouts go under each worker file's `x-house`.
- The worker body is that agent's fixed prompt. Keep each short: its job, what its packet holds (decision 18), and the result file it writes.
- Non-builder agents are Herdr children of the caller, and don't get their own space (decision 10).


## Scope and boundaries
Allowed:
- `factory/workers/<seven>/worker.md`, and the worker list in `factory/factory.yaml` (workers only)
- `launch.py`: the new `worker` subcommand and the helpers it needs
- a new `validate_result.py`
- tests, `check_factory` for the worker fields, and one line in `launch.md`

Off limits:
- builder and coordinator workers, stages, edges, and `x-runner` (sk-xr6.14)
- the loop record (sk-xr6.13 and sk-xr6.15)

Running siblings, expect merges with them:
- sk-xr6.13 (launch.py round and fallback events)
- sk-uht (factory.yaml approval gates, check_factory)
- sk-czw and sk-mar (closeout.py)
- sk-lnd


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.16 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-16-workers. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
