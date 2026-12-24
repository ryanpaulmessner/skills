# Brief: sk-3ww

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/inboxrule on chore/sk-3ww-inbox-rule. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-3ww`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-3ww --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-3ww question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-3ww/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-3ww images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-3ww/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-3ww report] ~/dev/utils/skills/builds/sk-3ww/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Round 2: the skills name the inbox command, so a session that was never shown its help text still finds and uses it; and the question example a session copies is runnable.


## This round
Round 1 found no failure, but the coordinator's baseline was wrong: it handed each session the `docket message new --help` text. The real gap in the ticket is discovery: no skill mentions the inbox, so a session has no reason to look for it. This is reference material, so test retrieval, not behaviour under pressure. Your round 1 side finding (none of the five question commands carried `--kind`, `--title` or `--ask`) is in scope too.


## Read first
- ~/dev/utils/skills/builds/sk-3ww/report.md
- builds/sk-3ww/report.md (round 1)
- skills/tickets/SKILL.md lines 56-60 (the ask.py sentence and the record kinds list); `docket question new --help`, `docket message new --help`
- skills/dispatch/chat.md does not exist on main yet (it arrives with pull request 120): do not create it


## Tickets
sk-3ww. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: retrieval test, five reps before and five after, same prompt.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e9aa2c29c4b20a7237b4eb4d319ffaf2c510fd0f: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Retrieval baseline: five fresh read-only sessions given only the current tickets skill text (no help text), same two cases as round 1 plus a third: a build reported a finding the owner should read later, with no decision in it. Ask for the exact commands. Expect the baseline to fail case 1 and 3 (no inbox command known). If it does not fail, change nothing.
- Fix in skills/tickets/SKILL.md, in the record kinds list: one new list item for the inbox, in the same form as its neighbours: when (an answer to a question the owner asked; a finding to read later), the command with its required flags (`docket message new --from <name> --ticket <id> [--asked '<his question>'] --title … --body …`), and the limit (never for a decision or a required action; nothing waits on a message; builds report to the coordinator instead).
- In the same list, make the decision item's command runnable as written through ask.py: it must show `--kind`, `--title`, `--ask` and, for a choice, `--option`, with `--recommend`. Shorten elsewhere in that paragraph if needed to pay for the bytes; do not touch the owner step item (sk-7gq is editing it).
- After: five reps, same prompt. Score case 1 and 3 on using a message, case 2 on a question whose stated command has all required flags.
- Sessions as in round 1 (labels `scratch=1`, `ticket=sk-3ww`; `hc kill` each when scored).


## Scope and boundaries
- Allowed: skills/tickets/SKILL.md, the record kinds list and the sentence before it. No description changes (`python3 scripts/check.py` is at ~2469 of 2500 always-on tokens).
- Create no docket records, including messages, in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-3ww devserve up`; otherwise use the launch owner inboxrule. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-3ww/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Before/after table for the three cases; after is five of five on each, or the report says which case still fails and why.
- `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass; one commit.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
