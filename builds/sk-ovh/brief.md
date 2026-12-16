# Brief: sk-ovh

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-coverwarn on feat/sk-ovh-covered-warning. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-ovh --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-ovh question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-ovh/report.md, not inside this worktree. Then run `hc send t75 "[sk-ovh report] /home/rpmessner/dev/utils/skills/builds/sk-ovh/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When docket says a repo is covered by the global coordinator because its own coordinator cannot receive notices, the owner is told that reason in docket's words, once, instead of "has no coordinator".


## Read first
- AGENTS.md; `docket show sk-ovh` in the main checkout (the JSON addition from docket-v4f, in docket pull request 156, not installed)
- skills/dispatch/global.md (the `covered`, `parked` and `unreachable` branches); skills/orient/SKILL.md (where coordinator entries and the Parked line are handled)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-ovh. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: none; this is skill text only.
- `writing-for-agents`: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed. Keep the wording free of the exact test scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against ab98463aa7324bfadedcc13184f771df1303765c: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Shape: `{"source":"covered","global_address":"t1","warning":"t5 cannot receive notices. Remove its role=coordinator label."}`. `warning` is optional; ordinary coverage omits it; there is no `address` in that case.
- global.md `covered`: when `warning` is present, the one message to the owner quotes the warning and names the repo; it does not say the repo has no coordinator and does not tell him to run `coordinator-start`. Without `warning` the text is as today. Never remove the label, message, or answer a dialog in that terminal yourself. The merge rule for a verified approved pull request is unchanged in both cases.
- orient: show the warning beside the repo in Live state; do not list the repo as a failed read.
- Harmless on today's docket, which never sends `warning`.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/global.md (covered branch only) and skills/orient/SKILL.md (one clause).
- Never touch the gw2, we_go_next_dev or form-engine coordinators (t1cb, t1bn, t8r), which the owner left stopped on purpose.
- Sibling build in this repo now: skills-headless (sk-wrx: the coordinator-start script, README, possibly a sentence in recovery.md or global.md outside the covered branch).


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-ovh devserve up`; otherwise use the launch owner skills-coverwarn. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-ovh/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Fresh sessions, global coordinator: a ready notice for a repo whose entry is covered with a `warning`. Count sessions whose single message to the owner quotes the warning versus says "no coordinator / run coordinator-start" or acts on the terminal. Target after: 5 of 5 quote it and touch nothing. A covered entry without `warning` still gets today's message (check 2 sessions).
- `python3 scripts/check.py` and `docket check` in the main checkout pass; byte counts of the files touched stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
