# Brief: sk-47l

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-linkedhold on fix/sk-47l-linked-holds. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-47l --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-47l question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-47l/report.md, not inside this worktree. Then run `hc send t75 "[sk-47l report] /home/rpmessner/dev/utils/skills/builds/sk-47l/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The wake-up check understands docket's new linked holds: a hold that points at an open question or step counts as waiting and is never called stale for that reason, and an old owner hold that duplicates another ask is surfaced at once so the coordinator releases it. It works with the docket installed today and with docket-s1m once installed.


## Read first
- AGENTS.md; `docket show sk-47l` in the main checkout
- /home/rpmessner/dev/utils/docket/builds/docket-s1m/report.md (read only: the rules and JSON; docket-s1m is built but NOT installed). If a field name there differs from the ticket, follow the report and say so.
- skills/dispatch/scripts/go-state.py (`hold_state`, `unreported`, the open question and step reads in `main`) and test_go_state.py
- skills/dispatch/SKILL.md Hold sub-bullets and the `stale_holds` paragraph (file is 9,790 of 9,800 bytes); skills/tickets/SKILL.md hold paragraph


## Tickets
sk-47l. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of go-state.py with its fake docket.
- No fresh-session test unless you change skill wording that tells the coordinator what to do; a one-clause mention of the linked form does not need one.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 369019629a9e9c2b41cc84406c7e1df7f96ae30b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- docket-s1m: `docket hold ID --waits-on <question id|step id> --reason <note>` adds no owner action, reads `waiting_on_you`, and ends when the ask closes. Hold objects gain `ask_text` for linked holds. `hold --list --json` gains `other_open_ask` on old owner holds that duplicate another ask. `hold --waits-on owner` will exit 2 when the ticket already has an open question or step, or when the reason starts with waits/waiting/blocked/pending.
- go-state.py already reads open questions and open steps once per run; reuse those reads. A hold whose `waits_on` is the id of an open question or open step is waiting: not stale, and its ticket is excluded from `unreported`. If that ask is no longer open, the hold is stale immediately (its reason for waiting is gone), like a hold on a closed ticket, but still only after the existing one-hour age rule unless the report says docket removes such holds itself, in which case leave it alone.
- A hold carrying `other_open_ask` is listed under `stale_holds` at once, whatever its age, with a field naming the duplicate ask, so the coordinator releases it this turn.
- Do not look up a question or step id as a ticket in other repos.
- Skill text: at most one clause, in the tickets skill's hold paragraph, naming the linked form as the only way to hold beside an existing ask. Do not edit dispatch SKILL.md unless the `stale_holds` paragraph must name the duplicate case; stay under 9,800 bytes.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py and test_go_state.py; skills/tickets/SKILL.md (one clause); skills/dispatch/SKILL.md only as stated.
- Read docket only; create no holds, questions or steps outside a scratch repo. Do not install or build docket.
- Sibling build in this repo now: skills-parked (sk-lr1: global.md, launch.md, launch.py, orient; possibly one clause in dispatch SKILL.md). Stay out of those files.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-47l devserve up`; otherwise use the launch owner skills-linkedhold. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-47l/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: a hold linked to an open question is not stale and its reported ticket is not listed as unreported; the same for an open step; a hold linked to an answered question older than an hour is stale; a hold with `other_open_ask` is stale at once with the duplicate named; today's hold shapes give unchanged output.
- Real run of this branch's go-state.py from the main checkout exits as today with the same keys.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated for any skill file touched.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
