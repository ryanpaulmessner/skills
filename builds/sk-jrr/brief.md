# Brief: sk-jrr

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/ticketcopy on fix/sk-jrr-design-round-ticket-copy. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-jrr`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-jrr --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-jrr question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-jrr/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-jrr images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-jrr/report.md, not inside this worktree. Then run `hc send t75 "[sk-jrr report] /home/rpmessner/dev/utils/skills/builds/sk-jrr/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build never leaves a copy of its ticket file in its worktree, so retire and another round are not refused over one.


## Read first
- AGENTS.md; `docket show sk-jrr` in the main checkout
- skills/dispatch/brief-template.md (Standing rules, the Tickets section) and skills/dispatch/launch.md (design round lines)
- Two real incidents, both in docket on 2026-12-15: a design-round build left an untracked ticket copy and `closeout.py retire --design-round` refused; a parked ordinary build (docket-lqi.3, launched 2026-12-13) had two untracked ticket copies and `launch.py round` refused. So this is not only design rounds. In both, the ticket file was new and still untracked in the main checkout, so the build's branch did not contain it.
- skills/writing-for-agents/SKILL.md and builds/sk-206/report.md (how the last wording change here was tested)


## Tickets
sk-jrr. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: baseline first. Five fresh read-only sessions against the current brief text, then five after, same prompt, the fix never named in the prompt. If the baseline does not fail, stop editing the brief and report that; then the right fix is the refusal text (see Decisions).

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 91355caeee82fad241dabc4053b0de9293062f42: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- First find the cause: say in the report which instruction or tool behaviour makes a build create `tickets/<id>.md` in its worktree (candidates: running `docket` with the worktree as cwd when the ticket is not on the branch; copying the file to read it; `docket update --status in_progress` run in the worktree). Read the template and reason from it; a scratch docket repo with a worktree (temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME) may be used to probe. Never probe in a real repo.
- Scenario prompt for the sessions: give the session the Standing rules and Tickets sections of a filled brief for ticket sk-900 whose ticket file exists only in the main checkout, and ask it to state the exact commands, with their working directory, it runs to read and claim the ticket. Pass = every docket command names the main checkout as its directory and no file is created under the worktree's tickets/. Fail = docket run in the worktree, or the ticket copied in.
- The edit: at most two lines in brief-template.md's Standing rules or Tickets section. If the baseline passes, instead make the dirty-worktree refusal (the shared check in skills/dispatch/scripts/launch.py `clean_runtime_dirs`, merged today) add one sentence when the refused file is an untracked `tickets/*.md`: that it is a stray copy, the ticket lives in the main checkout, and the coordinator may delete the copy after comparing. Test that failing first. One fix, not both.
- Sessions: `hc run --bg`, model `openai-codex/gpt-6.3-astra`, `--tools read --no-mcp --no-skills --no-context-files --no-session`, labels `scratch=1` and `ticket=sk-jrr`, at most five at a time; score from what each stated; `hc kill` each when scored.


## Scope and boundaries
- Allowed: skills/dispatch/brief-template.md; or skills/dispatch/scripts/launch.py with its test. Nothing else.
- A coordinator change (sk-xat, worktree designline) edits launch.py's `start` resume branch and test_launch.py; stay away from those lines.
- Run tests with `nice -n 19`.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-jrr devserve up`; otherwise use the launch owner ticketcopy. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-jrr/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The cause named with evidence; a before/after table (five of five after, with the baseline count), or the failing-first test for the refusal text.
- `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass (and under `uv run --python 3.9 --no-project` if code changed).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
