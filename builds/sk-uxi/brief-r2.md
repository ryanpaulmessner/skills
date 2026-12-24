# Brief: sk-uxi

## This build
- Ticket: sk-uxi
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/uxi-edit-tool on fix/sk-uxi-edit-tool
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): uxi-edit-tool
- Base: e6353dda7bd8b56022fedb915a328ed4284c3179
- Report: ~/dev/utils/skills/builds/sk-uxi/report-r2.md
- Test-session model: anthropic/claude-haiku-5-5

## Goal
Every build brief tells the builder to create and change files with the edit or write tool, never with heredocs, `cat >>`, `tee` or `sed -i` inside a compound command, because the guard refuses writes it can't place.


## This round
sk-oc9 merged (PR 230): the fixed rules moved from `skills/dispatch/brief-template.md` into `factory/workers/builder/worker.md`, and the template no longer has Standing rules.

1. Merge `origin/main` into `fix/sk-uxi-edit-tool` (`git fetch origin`, then `git merge origin/main`).
2. Move your line into the worker body's standing rules in `factory/workers/builder/worker.md`, once. Keep it out of the template.
3. Move the test with it: assert the line appears exactly once in the worker body (see `test_first_prompt_starts_with_worker_body_then_brief_without_repeating_rules` in `test_launch.py` for how the body is read), and not in the rendered brief.
4. Rerun the gates and record them with `closeout.py gate`.


## Read first
- `docket show sk-uxi` in the main checkout.
- `skills/dispatch/brief-template.md` and `factory/workers/builder/worker.md`.
- `skills/dispatch/scripts/test_launch.py`'s brief-rendering tests.


## Tickets
sk-uxi

## Skills
Use `tdd` at the brief-rendering test: the rendered prompt carries the line once. Use `writing-for-agents` for the wording: one line, with the reason in a few words.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e6353dda7bd8b56022fedb915a328ed4284c3179: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- One line beside the existing tool and terminal rules. No guard change.
- Put it in `brief-template.md`. sk-oc9 (running) is moving the fixed rules into `factory/workers/builder/worker.md`; expect a merge, and whichever lands second moves the line.


## Scope and boundaries
Allowed: `factory/workers/builder/worker.md`, `skills/dispatch/brief-template.md` (only to drop your line if the merge kept it), `skills/dispatch/scripts/test_launch.py`.

## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-uxi devserve up`; otherwise use the launch owner uxi-edit-tool. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-uxi/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Design
None: nothing a user sees changes.


## Done when
- The rendered brief carries the line once, and the test passes.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-uxi --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/uxi-edit-tool. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

