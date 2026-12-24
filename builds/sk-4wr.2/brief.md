# Brief: sk-4wr.2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/pairstart on feat/sk-4wr.2-pair-start. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.2`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.2 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.2/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.2 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.2/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.2 report] ~/dev/utils/skills/builds/sk-4wr.2/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
One command starts or finds the pair of sessions for a repo: a chat session (`role=owner-chat`) the owner talks to and the coordinator loop (`role=coordinator`), in one Herdr space; and `orient` gives each role its own summary.


## Read first
- AGENTS.md; `docket show sk-4wr.2` and `docket show sk-4wr` in the main checkout
- builds/sk-rep/plan.md: sections 1, 3 and 5 (writer rule B, identity, naming)
- skills/dispatch/scripts/coordinator-start and test_coordinator_start.py (prompts, `existing`, `verified_address`, resume)
- skills/orient/SKILL.md; skills/dispatch/SKILL.md, recovery.md, global.md
- `hc --skill` for labels, spaces and `hc get`
- skills/dispatch/scripts/handoff_model.py (merged): the vocabulary the later tickets use


## Tickets
sk-4wr.2. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the coordinator-start command line with the fake hc in test_coordinator_start.py.
- `writing-for-agents` for the chat session's start prompt and the orient text: these are documents an agent reads.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cf1a5554677fbb079008be4f261988574206150: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The owner chose the split, writer rule B (by source), one pair per active repo, trial in skills first (sk-q-e3cbe037e7ad771e).
- Identity contract, used by sibling tickets, do not vary it: a session's role is its live Herdr label `role` on the terminal `$HC_TERMINAL_ID` resolves to, value `coordinator` or `owner-chat`, together with its main checkout. Names are `<repo>` for the coordinator (unchanged) and `<repo>-chat` for chat. Both carry the same `herdr.space`. A name alone never identifies a role. `role=global-coordinator` is unchanged.
- coordinator-start gains a way to start or focus the chat session for a repo (a flag or subcommand; keep today's invocations working unchanged). Reuse a live match; refuse a duplicate role for the same main checkout; a finished session is resumed as today.
- The chat session's start prompt states its role in a few lines: answer the owner from the records (docket, pull requests, build documents); record what the owner says as tickets and instruction notes; file questions that come from the conversation; never launch, send to a build, hold, release, publish, merge, retire or close; when the owner wants one of those, write the note for the coordinator and say "recorded". Put the long form in a new file `skills/dispatch/chat.md` that the prompt points to, the way GLOBAL_PROMPT points to global.md.
- The agent program for each role is a parameter, not hard-coded to one vendor: starting either role with pi must be possible (model flag passed through). Default stays what it is today. Do not change closeout.py attribution here.
- orient: one short added block saying what to lead with per role (chat: the owner's outstanding decisions, pending instructions, what changed, one next action; coordinator: unhandled instruction notes, live builds, missing reports, holds, slots, review state). orient stays read-only.
- Siblings running now: sk-4wr.4 (new ask script), sk-4wr.6 (launch.py, brief-template.md), sk-4wr.7 (closeout.py). Stay out of those files.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its test, new skills/dispatch/chat.md, skills/orient/SKILL.md, at most two lines in skills/dispatch/SKILL.md (9,000 byte cap; no description changes; check.py budget is at ~2469/2500).
- Tests use the fake hc only. Start no real sessions. Never edit anything under ~/.claude/hooks or ~/dev/dotfiles.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.2 devserve up`; otherwise use the launch owner pairstart. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.2/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: start chat for a repo creates one session with `role=owner-chat`, name `<repo>-chat` and the coordinator's space; a second start focuses the same one; a duplicate live role for the checkout is refused; a finished chat session is resumed; the existing coordinator and global paths behave as before; a pi launch of either role builds the right command.
- The report gives the exact command the owner will type to start the pair in skills.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
