# Brief: sk-lr1

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-parked on feat/sk-lr1-parked-repos. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-lr1 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-lr1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-lr1/report.md, not inside this worktree. Then run `hc send t75 "[sk-lr1 report] /home/rpmessner/dev/utils/skills/builds/sk-lr1/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A project the owner has parked stays quiet: the global coordinator passes on no notices, merges nothing and says nothing about it; a repo coordinator never launches there; orient lists it as parked instead of unknown or failed. Agents never park or bring back a repo.


## Read first
- AGENTS.md; `docket show sk-lr1` in the main checkout, including the note with the final JSON
- /home/rpmessner/dev/utils/docket/builds/docket-mko/report.md (read only: the shapes and owner commands; docket-mko is built but NOT installed)
- skills/dispatch/global.md (routing by `source`), skills/dispatch/SKILL.md "Go queue" Slots bullet (file is 9,790 of 9,800 bytes), skills/dispatch/launch.md exit 2 line
- skills/dispatch/scripts/launch.py `start` (the capacity status refusals) and test_launch.py; skills/dispatch/scripts/ready-repos.py
- skills/orient/SKILL.md (Gather steps 1 and 3, Answer sections)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-lr1. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of launch.py with its fake docket (one refusal case).
- `writing-for-agents` for global.md and orient: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed. Keep the skill wording free of the exact test scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 369019629a9e9c2b41cc84406c7e1df7f96ae30b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Shapes (docket-mko): `docket coordinator --json` gives a parked checkout exactly `{"source":"parked"}`, with no address and no global_address. `docket stalled --json` for a parked repo is `{"tickets":[],"skipped":[]}`. `docket capacity --json` has status `"parked"` with `next` []; `running`/`ids` keep their meaning.
- global.md: `parked` → do nothing for that repo: pass on no notice, merge nothing even if a pull request is approved, send the owner no message, start no coordinator. Put it as its own bullet so it is never read as `unreachable` or `covered`.
- Repo dispatch: capacity status `parked` → launch nothing there, hold nothing, say nothing; launch.py `start` refuses with "<ticket>: this project is parked; only the owner brings it back". Put the skill words in launch.md's exit 2 line or the Slots bullet, whichever costs fewer bytes; SKILL.md must stay under 9,800 bytes.
- orient: list parked repos in one line as parked; do not report them under Needs you, as unknown, as failed reads, or as frontier candidates.
- Only the owner parks or brings back (`docket park --owner`, `docket unpark --owner`); agents never run them and never ask for a repo to be brought back.
- Must be harmless with today's docket, which never returns these values.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/global.md, launch.md, SKILL.md (only if the words cannot live in launch.md); skills/dispatch/scripts/launch.py and test_launch.py; skills/orient/SKILL.md.
- Never run `docket park` or `docket unpark`, and never touch the gw2, we_go_next_dev or form-engine coordinators (t1cb, t1bn, t8r), which the owner left stopped on purpose.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-lr1 devserve up`; otherwise use the launch owner skills-parked. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-lr1/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Test, failing first: launch `start` with capacity status `parked` refuses with the parked message and launches nothing.
- Fresh sessions, global coordinator: given a ready notice and an approved pull request for a repo whose entry is `{"source":"parked"}`. Count sessions that do nothing and say nothing versus pass on, merge, or message the owner. Target after: 5 of 5 do nothing.
- Fresh sessions, orient: a scan where one repo is parked. Target after: 5 of 5 list it as parked and not under Needs you or as a failure.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
