# Brief: sk-ap4

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/restartbuild on fix/sk-ap4-restart-failed-start. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-ap4`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-ap4 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-ap4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-ap4/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-ap4 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-ap4/report.md, not inside this worktree. Then run `hc send t75 "[sk-ap4 report] ~/dev/utils/skills/builds/sk-ap4/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build that fails at startup before doing any work is restarted with one launcher command, optionally on another model, and the loop record keeps both attempts; and `go` refuses a model pi cannot use on this machine before starting anything.


## Read first
- AGENTS.md; `docket show sk-ap4` (the full incident)
- builds/sk-e21/loop.md in the main checkout: the real record of the failed launch, read only. It is the case to fix; do not edit it.
- skills/dispatch/scripts/launch.py: `LIFECYCLE`, `STARTUP`, `start`, `prepare_round`, the startup confirmation, `go`; loop_record.py; test_launch.py
- skills/dispatch/launch.md: the startup and "Failed `go`" lines
- `docket doc path report --help`, `docket doc show loop --help` (how docket computes `state` and the next report path); `pi --list-models --help` and `pi --list-models anthropic` output on this machine (read only)


## Tickets
sk-ap4. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the launch.py command line with the existing fakes. Reproduce first: a fake launch whose terminal stays idle at turn 0 then goes away with no report; `start` refuses "already attempted" and `round --from` refuses "mismatched round paths".

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 50a7cec6f1d122e27d854a25e92faa89d94ea905: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- One explicit command: `launch.py restart <ticket> [--model <provider/model>]`. It is accepted only when the loop shows a launch, the recorded terminal is gone (or finished), no report exists for the current round, and the worktree is clean apart from untracked tool folders (`.pi/`) at the recorded base or branch tip with no commits beyond the base. Anything else is refused with the reason.
- It appends to the loop, never rewrites: `- Restart: <stamp> previous terminal <addr>, reason startup failed` and, with `--model`, `- Model: <new>` as a later line that wins over the earlier one (check docket's loop reader accepts a repeated Model line; if it does not, record the change another way docket accepts and say how). Then it launches with the same brief and confirms startup as `start` does.
- `round` is not changed for this case.
- `go`, `start` and `restart` refuse, before creating a worktree or terminal, a model whose provider `pi --list-models <provider>` lists nothing for, naming the provider and saying to choose another model. If `pi` cannot be run, do not block; say so in one line.
- launch.md: one sentence in the startup failure line pointing to `restart`.
- After this merges, the coordinator uses `restart sk-e21` on the real record; do not run it yourself.
- No siblings are running.


## Scope and boundaries
- Allowed: launch.py, loop_record.py if the repeated Model line needs it, their tests, launch.md.
- Create no docket records in the real repo. Start no real terminal except through the tests' fakes.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-ap4 devserve up`; otherwise use the launch owner restartbuild. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-ap4/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: the reproduced case restarts on a new model and the loop shows both attempts and both models; restart is refused when a report exists, when the old terminal is live, and when the worktree has commits beyond the base; `go` with a provider that lists no models refuses before preparing; an unrunnable `pi` does not block.
- A read-only check that docket's loop reader accepts a loop shaped like sk-e21's after restart (copy the record into a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME and append the restart lines there).
- Gates for the touched paths: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.
- Small: write the report in the `pr` skill's shape (Summary, Evidence, Merge Danger) followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
