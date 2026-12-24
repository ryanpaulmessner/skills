# Brief: sk-lnd

## This build
- Ticket: sk-lnd
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/lnd-refused-ask on fix/sk-lnd-refused-ask
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): lnd-refused-ask
- Base: e6353dda7bd8b56022fedb915a328ed4284c3179
- Report: ~/dev/utils/skills/builds/sk-lnd/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
If a build's question to its coordinator is refused before it's sent, the build writes the question to `builds/<ticket>/question.md`, sends only that path, and waits. If that send is refused too, it stops and waits; it never goes ahead on a question it couldn't ask.


## This round
Your base (e6353dda) predates sk-oc9. On main, the builder's fixed rules no longer live in `skills/dispatch/brief-template.md`. They're in `factory/workers/builder/worker.md`, sent as the build prompt, and the template holds only task fills plus `## This build`. That's what your report's "integration with sk-oc9" note foresaw. Do the integration now:

1. Merge main into your branch (`git merge main`; local main is at 178f10d or later).
2. Move the refused-question fallback into `factory/workers/builder/worker.md`, beside the existing retry rule (the line beginning "If a report or question send is refused or fails"). Keep the precedence over that retry rule explicit, and keep it rendering once.
3. Remove it from `brief-template.md` if the merge leaves any of it there.
4. Point your regression test at the worker body, or at the rendered prompt (`self.prompt(...)` in `test_launch.py`), not the brief.
5. Keep the `SKILL.md` coordinator line.
6. Rerun the same three gates and record them with `closeout.py gate`, then send the report again.

## Read first
- `docket show sk-lnd` in the main checkout.
- `skills/dispatch/brief-template.md` (the build loop and "send material blockers to the coordinator" lines) and `factory/workers/builder/worker.md`.
- `skills/dispatch/launch.md` and `SKILL.md` (Observe and steer: how coordinators read build questions).
- `skills/dispatch/scripts/test_launch.py`'s brief-rendering tests.


## Tickets
sk-lnd

## Skills
Use `tdd` at the brief-rendering test: the rendered prompt carries the fallback rule once. Use `writing-for-agents` for the wording: one or two lines.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e6353dda7bd8b56022fedb915a328ed4284c3179: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The rule: if `hc send` to the coordinator is refused, write the question to `builds/<ticket>/question.md` in the worktree and send `[<ticket> question] <path>` with no command text in the message. If that send is refused too, stop and wait.
- Coordinators read a question file like a report path: add one line to SKILL.md or launch.md.
- Put the rule where the fixed builder rules live. sk-oc9 (running) is moving them from `brief-template.md` into `factory/workers/builder/worker.md`. Put it in `brief-template.md` beside the existing "send material blockers" line, and expect a merge: whichever lands second moves the line.


## Scope and boundaries
Allowed: `skills/dispatch/brief-template.md`, `skills/dispatch/SKILL.md`, `skills/dispatch/launch.md`, `skills/dispatch/scripts/test_launch.py`.

Off limits:
- pi-jev-eye and Pi settings (dotfiles), Herdr, `launch.py` logic.
- Running siblings: sk-oc9 (`brief-template.md`, the builder worker file, `launch.py` prompt rendering), sk-ujc (`closeout.py` publish), sk-6us (`launch.py` worktree paths, a sweep script).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-lnd devserve up`; otherwise use the launch owner lnd-refused-ask. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-lnd/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Design
None: nothing a user sees changes.

## Done when
- The rendered brief carries the rule once, and the test passes.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-lnd --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/lnd-refused-ask. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

