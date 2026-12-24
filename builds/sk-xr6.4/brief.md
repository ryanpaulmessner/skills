# Brief: sk-xr6.4

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/factory-dispatch on feat/sk-xr6.4-factory-dispatch. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xr6.4`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xr6.4 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xr6.4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-xr6.4/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-xr6.4/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xr6.4 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xr6.4/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-xr6.4 report] ~/dev/utils/skills/builds/sk-xr6.4/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Dispatch follows the factory: no stage order or gate prose of its own. `launch.py`, fallback, recovery and `closeout.py` write stage-log entries and events themselves, through `loop_record.py stage` and `event` (sk-xr6.2, merged). Close-out publishes the log in the records PR, never in the build's own PR. A real skills build can then run the whole flow, select to close-out, with a matching log.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.4` and `docket show sk-xr6` in the main checkout.
- `docs/specs/factory.md`, decisions 8, 9 and 11. `docs/specs/factory.design.md`: the build-flow and failure-path sequence diagrams are the shape to follow.
- `factory/factory.yaml`: the 11 stages, the transitions, `x-house.stageEvents` and `x-house.abandon`.
- `skills/dispatch/scripts/loop_record.py`: `stage`, `event`, `tally`, and the open notes in its PR (191). docket's stage is set before the log append, and `docket doc show` lists the log lines as `unknown`.
- `skills/dispatch/SKILL.md`, `launch.md`, `closeout.md`, `go-queue.md`, `recovery.md` and `models.md`: the stage and gate prose that has to go.
- `skills/dispatch/scripts/launch.py` and `closeout.py`.


## Tickets
sk-xr6.4. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the `launch.py` and `closeout.py` CLIs with fake `hc` and docket. `codebase-design` before you move prose into the factory.

Write these tests first:
- `go` logs `select → prepare → build`, or `design` when the build is marked for design.
- A fix round logs `review → correct`, and the next round logs `correct → review`.
- `publish` logs `publish`, approved merge logs `merge-approval → integrate`, and `retire` logs `close-out → end`.
- `fallback`, recovery (`restart` and `resume`), a hold, and needs-coordinator each log an event, and the stage doesn't change.
- An off-graph step taken by hand still logs as `off-graph`.
- The records PR from `closeout.py records` or `retire` carries `loop.md` with its log. The build's own PR doesn't.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against fd3b5d124f03e5d41d7aadaa8d361de4ef61bdb5: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Stages come only from `factory/factory.yaml`. An `rg` for the old stage list should find it only there.
- Don't add a stage or a gate that dispatch doesn't have today. If the factory and today's dispatch disagree, stop and send me the difference as a question. Ryan decides it (the ticket's own risk note).
- Keep the coordinator's name and role label as they are, and chat sessions too. docket and Herdr aren't touched.
- The end-to-end proof is a real build's loop record. It can only happen after this merges, so the coordinator runs it on the next skills build and the ticket closes only then. Your report should say exactly what that log must show.


## Scope and boundaries
Allowed: the dispatch skill files and scripts (`launch.py`, `closeout.py`, `loop_record.py` only to fix the open notes above, `recovery.md`, `SKILL.md`, `launch.md`, `closeout.md`, `go-queue.md`, `models.md`) and their tests.

Off limits: `factory/` (read only, except a doc fix the checks need, which you should ask me about first), docket and Herdr.

Running: sk-69t is fixing `launch.py round`'s half-written state. Keep your round changes compatible with it, because `publish` merges main.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xr6.4 devserve up`; otherwise use the launch owner factory-dispatch. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xr6.4/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- `rg` for the old stage list hits only `factory/`.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.4 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/factory-dispatch. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
