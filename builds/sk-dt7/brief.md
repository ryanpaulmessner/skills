# Brief: sk-dt7

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/headlessexpect on feat/sk-dt7-headless-expect. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-dt7`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-dt7 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-dt7 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-dt7/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-dt7 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-dt7/report.md, not inside this worktree. Then run `hc send t75 "[sk-dt7 report] ~/dev/utils/skills/builds/sk-dt7/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
From the docket window the owner can start a missing chat beside a coordinator on another machine: `coordinator-start <repo> --pair --headless --json --expect ADDRESS` starts only the missing chat, focuses nothing, and prints both roles.


## Read first
- AGENTS.md; `docket show sk-dt7`, including any notes (the docket coordinator may add the exact contract there)
- skills/dispatch/scripts/coordinator-start (`main` refusals around lines 279-292 and 332-337, `ensure`, `existing`, `pair_space`, `pair_plan`, the `--pair --headless --json` path from sk-mdw) and test_coordinator_start.py


## Tickets
sk-dt7. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the coordinator-start command line with the existing fakes for `hc` and `herdr-app`.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8945facaa29b9d6bf3d70e113160978c0d0f917b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- `--pair --headless --json --expect ADDRESS`: ADDRESS must be the repo's live repo coordinator (role=coordinator, this main checkout, no `scope` label); otherwise refuse with the same message `--pair --focus --expect` gives for a wrong coordinator, exit as that path does, start nothing.
- If chat is missing, start it in ADDRESS's `herdr.space` exactly as `--pair` does; if chat is live in that space, start nothing; if chat is live in another space, refuse as `--pair` does today.
- Never call `herdr-app` on this path (no focus, no tab rename).
- Print one JSON line, the same shape as `--pair --headless --json`: `{"coordinator":{"address":"…","role":"coordinator"},"chat":{"address":"…","role":"owner-chat"}}`.
- `--expect` without `--pair` keeps requiring `--focus`; every existing combination behaves as today.
- If the docket coordinator's contract (ticket note) differs from these lines, follow the note and say where in the report.
- Running sibling: sk-e21 (`scopedcoord`) is adding `--scope` to the same file. Keep this change self-contained (one branch in the argument checks and one in `ensure`) so the merge is small; do not add scope handling here.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and test_coordinator_start.py.
- Start no real coordinator or chat; fakes only.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-dt7 devserve up`; otherwise use the launch owner headlessexpect. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-dt7/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: only the coordinator live starts chat in its space and prints both roles with no `herdr-app` call; chat already live starts nothing and prints the same; a wrong, ended or scoped ADDRESS refuses and starts nothing; `--expect` without `--pair` or `--focus` is still refused; `--pair --focus --expect` unchanged.
- Gates for the touched paths: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.
- Small: write the report in the `pr` skill's shape (Summary, Evidence, Merge Danger) followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
