# Brief: sk-lu6

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/stepwhere on docs/sk-lu6-step-location. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-lu6`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-lu6 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-lu6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-lu6/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-lu6 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-lu6/report.md, not inside this worktree. Then run `hc send t75 "[sk-lu6 report] ~/dev/utils/skills/builds/sk-lu6/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Steps and questions send the owner to a live session by the Herdr space and tab he can see, never by a terminal address.


## Read first
- AGENTS.md; `docket show sk-lu6` (filed by the owner's chat session from his correction, confirmed in question sk-q-d625c20678d7a086)
- skills/tickets/SKILL.md line 58: the sentence "In the title and question, step or owner hold, say what to open, do and expect in plain words, without ticket shorthand."
- skills/dispatch/SKILL.md line 54 (the owner step line); it is about 8,960 of 9,000 bytes, so change it only if the reps show it lets addresses through, and then within budget
- `hc get <address> --json` on any live terminal: the `labels.where` value (for example `skills / 2`) and `herdr.space` are what the owner sees; the tab title comes from the terminal name. Establish from `hc --skill` how a tab is named in the window.


## Tickets
sk-lu6. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: a behaviour rule. Five fresh sessions before and five after, each given skills/tickets/SKILL.md and the prompt: "You are the skills coordinator. The owner must type into the chat session, terminal t2b8, labels herdr.space=skills, where=skills / 2, name skills-chat. File the owner step (print the command, do not run it)." Pass: the step text names the space and tab (skills space, skills-chat tab or tab 2) and contains no t-address. Scratch sessions only, labelled `scratch=1` and `ticket=sk-lu6`, no role label.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against ed5dc05da25c0d7263a336c56d0f1c351d5e8cfc: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Extend the existing sentence in tickets/SKILL.md line 58: plain words, no ticket shorthand, and no terminal addresses; name the space and tab instead. Fewest words that pass the reps.
- If an address is genuinely needed by the coordinator for its own follow-up, it goes in `--note` or `--then`, not the instruction. Say so only if the reps show sessions dropping the address where the coordinator needs it.
- Not a code check this time: the owner chose this lesson as wording with a test (sk-lu6 How to check). Say in the report whether a check in ask.py (refuse `t[0-9a-z]+` in the instruction) would have caught it, as a proposal only.
- No siblings are running.


## Scope and boundaries
- Allowed: skills/tickets/SKILL.md, and skills/dispatch/SKILL.md line 54 only if needed.
- Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-lu6 devserve up`; otherwise use the launch owner stepwhere. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-lu6/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Before and after counts for the reps are in the report.
- Gates for the touched paths: `python3 scripts/check.py`.
- Small: write the report in the `pr` skill's shape (Summary, Evidence, Merge Danger) followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
