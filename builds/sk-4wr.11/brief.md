# Brief: sk-4wr.11

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/tabnames on fix/sk-4wr.11-headless-tab-names. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.11`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.11 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.11 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.11/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.11 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.11/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.11 report] ~/dev/utils/skills/builds/sk-4wr.11/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A headless start (`coordinator-start … --headless --json`, as the docket window calls it) names the tabs it starts the same way the interactive start does: `coordinator` (or `coordinator <scope>`) and `chat`. Today the headless path returns before `rename_tabs`, so on 2026-12-17 a headless pair start left chat in a tab named "skills / 3".


## Read first
- AGENTS.md; `docket show sk-4wr.11`
- skills/dispatch/scripts/coordinator-start: `rename_tabs`, the end of `main()` (the `if args.headless:` block returns before the rename lines), `launch_space`
- skills/dispatch/scripts/test_coordinator_start.py (fake `herdr-app` and `hc`; the existing rename and headless tests)


## Tickets
sk-4wr.11. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the coordinator-start command line with the existing fakes: a headless pair start that starts chat calls `herdr-app do tab.rename` for the chat tab with `chat` and the coordinator tab with `coordinator`; a headless call that starts nothing renames nothing; the JSON reply is unchanged and still the only stdout line.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0599ebe9bdf8fc727a8135bc35c2a176893e81e9: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Rename only tabs for terminals this call started (as the interactive single-role path does with `starts`); never rename a tab for a terminal that was already live.
- Naming stays cosmetic: any herdr-app failure is swallowed and the JSON reply still prints. Print the JSON reply first, then rename, so a slow rename never delays the reply the window waits for (9 second deadline); keep `rename_tabs`'s 2 second bound.
- Headless with no Herdr app (layout None or no space): skip naming silently.
- Running sibling: sk-s2a (PR 151, issue chat) adds an `--issue` headless path in the same file. Keep the change to the end of `main()` and its tests; do not add naming for issue chats.


## Scope and boundaries
- Allowed: coordinator-start, test_coordinator_start.py.
- Create no docket records in the real repo. Do not run the real coordinator-start against the live Herdr.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.11 devserve up`; otherwise use the launch owner tabnames. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.11/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests above pass, plus the existing coordinator-start tests.
- Gates: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.
- Small: write the report in the `pr` skill's shape (Summary, Evidence, Merge Danger) followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
