# Brief: sk-xr6.2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/stage-log on feat/sk-xr6.2-stage-log. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-sonnet-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xr6.2`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xr6.2 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xr6.2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-xr6.2/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-xr6.2/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xr6.2 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xr6.2/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-xr6.2 report] ~/dev/utils/skills/builds/sk-xr6.2/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Every stage change of a build gets recorded in its loop record as an append-only stage log entry: time, from, to, reason, evidence, foreman address. The same call sets the docket stage. A step that the factory's graph doesn't allow is still recorded, marked `off-graph`. Fallback, recovery, hold and needs-coordinator are logged as events, not stages. A tally command reports progress toward the phase-1 bar: builds that ran the whole flow, off-graph steps, and whether the last 5 were clean.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.2` and `docket show sk-xr6` in the main checkout.
- `docs/specs/factory.md`, decisions 3, 6, 13, 14 and 18; `docs/specs/factory.design.md` for the stage graph.
- `factory/factory.yaml`, now on main: the stages, the transitions, and `x-house.stageEvents`. Read the allowed transitions from this file. Never copy them into code.
- `scripts/check_factory.py`: reuse its stdlib YAML loader to read the factory, and don't write a second parser.
- `skills/dispatch/scripts/loop_record.py` and its tests: how `loop.md` is written today.
- `docket --help` and `docket stage --help` (or whichever verb sets a ticket's stage). Probe the real CLI and don't guess.


## Tickets
sk-xr6.2. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the `loop_record.py` CLI. Write these tests first:
- An allowed change: appends an entry and sets the docket stage (fake docket).
- An off-graph change: still appends, marked `off-graph`, with the reason recorded.
- An event (fallback, recovery, hold or needs-coordinator): appends an event entry and leaves the stage unchanged.
- Earlier entries are never rewritten.
- The docket stage matches the last logged stage.
- Tally: over fixture loop records, counts builds that ran the whole flow (select through close-out), counts off-graph steps, and reports whether the last 5 were clean.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 420a3094a7afd342819fc6f2a318923fcd7bf50a: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The log lives in the build's loop record and goes out with close-out's records PR, never with the build's own PR.
- Stages are coarse: they map to the factory's 11 stages. Dispatch's live terminal states (launching, working and so on) are not stages.
- Nothing calls the new log from `launch.py` or `closeout.py` yet. sk-xr6.4 wires it in. Keep this ticket to the record, the docket stage call and the tally.


## Scope and boundaries
Allowed:
- `loop_record.py` and its tests.
- A tally command, as a subcommand of `loop_record.py` or a small new script in `skills/dispatch/scripts/`.
- Importing from `scripts/check_factory.py`.

Off limits:
- docket's code and ticket format.
- `launch.py` and `closeout.py`.
- `factory/` (read only).

Siblings running:
- sk-xr6.3: `launch.py` model selection.
- sk-7r1: `launch.py` fallback and restart.
- sk-y8q: `recheck.py`.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xr6.2 devserve up`; otherwise use the launch owner stage-log. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xr6.2/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.2 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/stage-log. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
