Default model: openai-codex/gpt-6.3-astra

# Brief: {tickets}

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal {coordinator}. Read `hc --skill` before driving terminals.
- Work only in {worktree} on {branch}. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket={ticket}`, at most five at a time; and the search helper in the second savings rule below. No other child sessions.
- Savings, in order of effect. Every step re-reads the whole history.
  1. Batch steps: send independent reads, searches and checks together in one step, and combine related shell commands. `git commit` and other guarded commands stay on their own.
  2. Start from the files and line ranges under Read first. Hand a wide search to a read-only helper that cannot start others and returns only the answer: in Claude Code the built-in `Explore` agent on a cheaper model (`model: haiku`). A harness without one does the search itself.
  3. Compact at about 150,000 tokens. Claude Code does it itself; then read the brief, ticket and report again as needed. In Pi, at that size stop at the next clean, green point and send a partial report listing what remains; the coordinator compacts or restarts you.
  4. Send long command output to a file outside the worktree and read only the end, plus a search for failures. Check the exit code itself: the end of a log can hide a failed test.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout {repo} (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket={ticket} --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send {coordinator} "[{ticket} question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under {repo}/builds/{ticket}/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send {coordinator} "[{ticket} images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it. If {repo}’s `docket branch --json` names a `code_repo` or its committed `docket.toml` has `local_design_pictures = true`, pictures stay local instead: copy the PNGs to {repo}/builds/{ticket}/evidence/NAME/FILE.png, do not commit or push them, send no `[{ticket} images]` message and wait for no commit; report each as `Image: builds/{ticket}/evidence/NAME/FILE.png` on its own line in evidence order.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to {report}, not inside this worktree. Then run `hc send {coordinator} "[{ticket} report] {report}"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
<<FILL: Goal>>

## Read first
<<FILL: Read first>>

## Tickets
{tickets}. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
<<FILL: TDD seams and other skills>>
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against {base}: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
<<FILL: Decisions already made>>

## Scope and boundaries
<<FILL: Scope and boundaries>>

## Browser checks
<<FILL: Browser checks>>
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-{ticket} devserve up`; otherwise use the launch owner {name}. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/{ticket}/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only for context (third savings rule), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
<<FILL: Design>>

## Done when
<<FILL: Done when>>

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
