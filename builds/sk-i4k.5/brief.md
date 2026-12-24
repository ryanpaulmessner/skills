# Brief: sk-i4k.5

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/i4k5-audit on docs/sk-i4k.5-skillopt-audit. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-i4k.5`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-i4k.5 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-i4k.5 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-i4k.5/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-i4k.5/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-i4k.5 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-i4k.5/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-i4k.5 report] ~/dev/utils/skills/builds/sk-i4k.5/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
SkillOpt at the pinned commit is audited against what the spec assumes, and, only if the audit passes, installed from source into a virtualenv outside this repo.


## Read first
- `docs/specs/skillopt-first-experiment.md`: decisions 9, 12 and 13, acceptance check 5, Ask-first boundaries. Owner decision 10 (install at Phase 0a once the audit passes) was approved in sk-q-afb9acc3ce26fd1e.
- `research/skillopt.md` (sk-i4k.1's refresh).


## Tickets
sk-i4k.5. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`research`: every claim cites file and line at the pin. Use `verify-before-claiming` for the install.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 2369424188e0647cc41ed653fc5a650a1ddf5772: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Pin: microsoft/SkillOpt `1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc`. Clone into a scratch directory outside the repo and check out that exact commit. Never PyPI.
- Audit `skillopt/engine/trainer.py`, `skillopt/optimizer/slow_update.py` and `skillopt/evaluation/gate.py`. Confirm:
  - the gate compares with strict `>`, so ties reject
  - slow and meta updates can be turned off by config
  - the training shape in decision 13 is expressible (one epoch, one batch of four, failure-only reflection, one patch, one worker, gate on)
  Name the config keys.
- If any assumption fails, stop: don't install. Report what differs, with file and line, as a question for the coordinator.
- Install, if the audit passes:
  - location: `~/.local/share/skillopt/venv`, Python ≥ 3.10 through `uv venv`, then `uv pip install` from the checked-out source at the pin
  - record the commit, the package version and `python -c "import skillopt"`
  - nothing goes inside the repo except notes
- Record the audit in `research/skillopt.md` (a dated section) and in `builds/sk-i4k.5/run-record/audit.json`.


## Scope and boundaries
Allowed:
- `research/skillopt.md`, `builds/sk-i4k.5/`
- a scratch clone and `~/.local/share/skillopt/`

Off limits:
- Running SkillOpt, any model call, and any house script importing SkillOpt.
- `evals/` (sk-i4k.4 is building the runner there).
- Running siblings: sk-i4k.4 (runner; it also fixes one word in the spec), sk-xr6.10 and sk-xr6.12 (factory), sk-f6d, sk-myi, sk-rh5.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-i4k.5 devserve up`; otherwise use the launch owner i4k5-audit. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-i4k.5/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The audit notes cite file and line at the pin.
- If it passed, `~/.local/share/skillopt/venv/bin/python -c "import skillopt, sys; print(skillopt.__file__)"` works, and the record shows the commit.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-i4k.5 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/i4k5-audit. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
