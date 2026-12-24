# Brief: sk-c7q

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/liveround on fix/sk-c7q-live-round. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-c7q`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-c7q --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-c7q question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-c7q/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-c7q images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-c7q/report.md, not inside this worktree. Then run `hc send t75 "[sk-c7q report] ~/dev/utils/skills/builds/sk-c7q/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
After a build has reported and its terminal is still open and idle, `launch.py round <ticket>`, `fill`, `start` send the round brief to that same session and record the round, instead of refusing with "inspect recorded terminal".


## Read first
- AGENTS.md; `docket show sk-c7q` in the main checkout
- skills/dispatch/scripts/launch.py: `available` (line 103), the state table near line 334, `round_tree`, `prepared`, `start`; test_launch.py
- skills/dispatch/SKILL.md lines on fix rounds and `round`
- builds/sk-rep/loop.md and builds/sk-rep/message-r1.md: the by-hand fallback this replaces


## Tickets
sk-c7q. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the launch.py command line with the existing fake hc/docket in test_launch.py: red first for a live idle terminal.
- `principles` → state-machine-skeleton: extend the existing table; do not add a parallel path.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 408db5840077fcb735f4d3eabf02a51c5c7def43: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- A recorded terminal that is live with native status idle or done: `round` prepares the round (next brief and report paths, Fix rounds +1 in loop.md), `fill` works as today, `start` delivers with one `hc send <address> "Read <round brief> and do what it says."` to the same terminal, confirms the turn started from native state, and records it. No new session, no new worktree.
- A recorded terminal that is live and working: still refuse, with a message that says the build is mid-turn.
- A finished terminal: today's behaviour unchanged (new session in the same worktree).
- Never `hc send --force`. A failed send leaves the round prepared and retryable.
- Siblings running now: sk-cj7 and sk-f20, both in closeout.py only. Stay out of closeout.py.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, test_launch.py, and at most two changed lines in skills/dispatch/SKILL.md (it has a 9,000 byte cap; check.py enforces budgets). No description changes.
- Tests use fakes only: start no real sessions, send to no real terminal except your coordinator.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-c7q devserve up`; otherwise use the launch owner liveround. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-c7q/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- New tests: live idle terminal → round/fill/start sends exactly one message naming the round brief, loop.md shows Fix rounds: 1 and the r2 report path; live working terminal refuses; finished terminal behaves as before; failed send is retryable.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
