# Brief: sk-1zd

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/blockedby on fix/sk-1zd-blocked-by-accounted. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-1zd`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-1zd --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-1zd question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-1zd/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-1zd images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-1zd/report.md, not inside this worktree. Then run `hc send t75 "[sk-1zd report] /home/rpmessner/dev/utils/skills/builds/sk-1zd/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The coordinator's board check stops reporting a Go ticket as a hidden mark when docket already accounts it as blocked by another approved ticket; it still reports one whose blocker is parked, missing or has no Go, with docket's root and reason.


## Read first
- AGENTS.md; `docket show sk-1zd` in the main checkout
- skills/dispatch/scripts/go-state.py and test_go_state.py (how `docket stalled --json` rows are read today, near the `accounted` handling)
- skills/dispatch/go-queue.md, the hidden-marks bullets
- `docket stalled --help` (read only)


## Tickets
sk-1zd. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at go-state.py's public output (the JSON keys and exit code), driven through the fake docket the existing tests use. Failing first for each case in Done when.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against cb315de0dc8d63c9df8d1a439c5404a89e0ef3a8: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Docket's shape (docket-tsq, not installed yet, so tests fake it): in `docket stalled --json`, `tickets[].accounted = {"kind": "blocked_by", "ticket": "<direct blocker id>", "reason": "<text>"}` for a Go ticket blocked by an open Go blocker. A parked, missing or Go-less blocker keeps `kind: "stalled"` with the root and why. Read the real field names for the stalled row from today's docket output and code already in go-state.py; do not invent new ones.
- A ticket accounted `blocked_by` is left out of `go_outside_queue` and does not cause exit 3. A ticket accounted `stalled`, or with no row (today's docket), behaves as today; when the stalled row carries a root and reason, include them in that ticket's `go_outside_queue` entry.
- Deferred tickets with a Go mark are still listed.
- go-queue.md: one or two lines in the hidden-marks bullet: blocked by approved work needs no line to Ryan and no hold; a stalled root does.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py, skills/dispatch/scripts/test_go_state.py, skills/dispatch/go-queue.md. Nothing else.
- Never touch ~/.claude/hooks/stalled-go.py.
- A sibling build (sk-rpu, worktree skills-pilogs) edits closeout.py, launch.py and their tests; no overlap expected.
- Run tests with `nice -n 19`. Remove any `.pi/` log your own sessions leave inside the worktree before reporting.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-1zd devserve up`; otherwise use the launch owner blockedby. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-1zd/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, each shown failing first: blocked Go ticket accounted `blocked_by` is absent from `go_outside_queue` and the exit is not 3 because of it; the same ticket accounted `stalled` is listed with root and reason; no row behaves as today.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` and `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
