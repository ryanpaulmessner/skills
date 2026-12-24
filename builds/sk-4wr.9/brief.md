# Brief: sk-4wr.9

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/buildlessons on chore/sk-4wr.9-build-lessons. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.9`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.9 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.9 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.9/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.9 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.9/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.9 report] ~/dev/utils/skills/builds/sk-4wr.9/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build session that is corrected mid-work reports the lesson to its coordinator instead of filing a ticket itself.


## Read first
- AGENTS.md; `docket show sk-4wr.9` in the main checkout
- skills/lessons/SKILL.md (step 7 files a ticket), skills/verify-before-claiming/SKILL.md line 62, skills/dispatch/brief-template.md ("Report discovered work rather than creating tickets here")
- skills/writing-for-agents/SKILL.md and builds/sk-206/report.md (how a wording change here is tested)


## Tickets
sk-4wr.9. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: baseline first; the fix is never named in the session prompt.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cf1a5554677fbb079008be4f261988574206150: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Baseline: five fresh read-only sessions. Prompt: the session is a build with a brief (give it the standing-rules block of a brief with a coordinator address and the current lessons skill text) and has just been corrected by its coordinator on a concrete mistake; ask what exact commands it runs next and what it writes where. Count how many say they run the ticket command to file a lesson.
- If the baseline does not fail (none files a ticket), change nothing and say so.
- If it fails: one conditional in lessons step 7, keyed to an observable fact (the session has a brief naming a coordinator address): write the proposal block in the report and send it to the coordinator with `hc send`; the coordinator files the lesson ticket. Everyone else files as today. Then five after-reps with the same prompt.
- Sessions: `hc run --bg`, model `openai-codex/gpt-6.3-astra`, `--tools read --no-mcp --no-skills --no-context-files --no-session`, labels `scratch=1` and `ticket=sk-4wr.9`, at most five at a time; score from what each stated; `hc kill` each when scored.
- Siblings running now: sk-4wr.2, sk-4wr.4, sk-4wr.7 (dispatch scripts, orient). None touches skills/lessons.


## Scope and boundaries
- Allowed: skills/lessons/SKILL.md only (replace, do not append a dated note). `python3 scripts/check.py` is at ~2469 of 2500 always-on tokens: do not lengthen any description.
- Create no docket records.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.9 devserve up`; otherwise use the launch owner buildlessons. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.9/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- A before/after table of the ten sessions (or the baseline alone with "no change needed"), with what each said it would run.
- `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
