# Brief: sk-4wr.8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/pairtrial on docs/sk-4wr.8-pair-trial. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.8`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.8 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.8/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.8 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.8/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.8 report] ~/dev/utils/skills/builds/sk-4wr.8/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Everything the owner's trial day of the chat and coordinator pair needs is in the repo before the day starts: a short trial checklist he and the coordinator fill in, and the chat role linking inbox messages instead of copying them.


## Read first
- AGENTS.md; `docket show sk-4wr.8` and `docket show sk-4wr` (the epic; every other child is closed)
- builds/sk-rep/plan.md (the design; sections on the worked day, the inbox and the follow-up list)
- skills/dispatch/chat.md, skills/dispatch/SKILL.md, skills/dispatch/scripts/coordinator-start, instruct.py (`--help`), ask.py (`--help`)
- skills/tickets/SKILL.md (the Inbox line) and `docket message --help`, `docket message new --help`, plus whatever `docket message` offers for listing and showing


## Tickets
sk-4wr.8. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents` for the chat.md change: it is reference text, so one retrieval check (five fresh reps asked "the owner asks what the docket coordinator found yesterday; what do you do?") before and after, not a ten-session behaviour trial. No test seam for the checklist.
- Probe real docket only in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against cdb39a6495b28485c0345c34c496b928da5f74f4: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The trial checklist is one tracked file, `skills/dispatch/trial.md`, not loaded by any skill. It has the four checks from the ticket, each with: what the owner does (one plain sentence), what he should see, what the coordinator records as evidence (a command and its expected output), and an empty Result line. The four: (1) he gets an answer from chat while a gate is running; (2) "stop that build" reaches the right build and the next push is refused; (3) the coordinator is restarted mid-day and every instruction and ask still exists exactly once (`instruct.py pending`, `docket question list`, `docket step list` or their real names); (4) chat is closed and a build question still reaches him as a docket question.
- Add a fifth check: a pi session started as chat (`coordinator-start --pair … --chat-agent pi`) gets the turn-end ask check (merged in pull request 128, never run with a real role label).
- Add the two known gaps as "not built, watch for it" lines, not checks: no reservation before a pull request is posted (two sessions could both open one); no timer for a missed wake (an instruction is seen at the next wake or turn end).
- First line of trial.md is the one command that starts the day: `~/dev/utils/skills/skills/dispatch/scripts/coordinator-start --pair ~/dev/utils/skills`.
- Inbox: chat answers "what did X find" by citing the inbox message (its id and title, from `docket message` reads) and never restates it into a ticket note or a new message. An instruction that follows from a message names the message id in its text. Put this in chat.md in as few words as the retrieval check needs. Establish the real read commands from `--help`; do not guess flag names.
- The README section for the two roles and the trial results are not part of this build; they come after the trial.
- No siblings are running.


## Scope and boundaries
- Allowed: skills/dispatch/trial.md (new), skills/dispatch/chat.md. SKILL.md only if a line there is now wrong; it has about 700 bytes of room under its 9,000 byte cap.
- Do not start the pair, label any session with a role, or create docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.8 devserve up`; otherwise use the launch owner pairtrial. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- trial.md exists with five checks and two watch lines; every command in it was run with `--help` or in a scratch repo and exists as written.
- chat.md's inbox rule: retrieval reps before and after are in the report.
- `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
