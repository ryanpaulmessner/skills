# Brief: sk-o52

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/instrhold on fix/sk-o52-instruction-hold. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-o52`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-o52 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-o52 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-o52/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-o52 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-o52/report.md, not inside this worktree. Then run `hc send t75 "[sk-o52 report] ~/dev/utils/skills/builds/sk-o52/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A stop holds its ticket with docket's own instruction target: `docket hold <ticket> --waits-on instruction:<stop id> --reason …`. Docket (docket-b34, installed at 7610e467) shows no step for it and never marks it stalled. Replace sk-y87's re-scope hold and reason-text matching with that target.


## Read first
- AGENTS.md; `docket show sk-o52`, `docket show sk-y87`
- `docket hold --help` (instruction:<12 lowercase hex>, "Run docket release <ticket-id> on resume"); `docket hold --list --json` and `docket stalled --json` with an instruction hold, probed in a scratch repo (temp HOME, XDG_CONFIG_HOME, XDG_DATA_HOME) to record the exact JSON shape (waits_on value, any new fields)
- skills/dispatch/scripts/instruct.py (`stop`, `stop_reason`, `release_resumed`, `binding_stops`), go-state.py (`stop_holds` and its filters), and their tests


## Tickets
sk-o52. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the instruct.py and go-state.py command lines with fake docket: stop runs `docket hold <ticket> --waits-on instruction:<id>`; the later resume's done releases only a hold whose waits_on is `instruction:<that stop id>`; go-state needs no reason matching.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 74eb78955ffd4b0197d151c81754a065e8f89a85: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Match the hold by its waits_on target, never by reason text. Keep a short human reason (e.g. `Stopped on the owner's instruction <id>; say "resume <ticket>" in chat`).
- Remove go-state's special filtering if docket's stalled board now accounts for instruction holds by itself (prove with the scratch probe); keep only what is still needed, and say which in the report.
- Holds placed by sk-y87's re-scope form may still exist (sk-3k1's stop was held with the older owner form, since released by the owner). Release-on-resume need not handle the old forms; say so in the report.
- Report the JSON shapes of `docket stalled --json` and `docket hold --list --json` for an instruction hold: the dotfiles coordinator asked whether its guards' inputs change.


## Scope and boundaries
- Allowed: instruct.py, go-state.py, their tests, one line in SKILL.md if it describes the hold.
- Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-o52 devserve up`; otherwise use the launch owner instrhold. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-o52/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests pass; gates `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.
- Small: report in the `pr` skill's shape (Summary, Evidence, Merge Danger), then `## Review notes` and `## JSON shapes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
