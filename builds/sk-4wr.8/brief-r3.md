# Brief: sk-4wr.8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/pairtrial on chore/sk-4wr.8-pair-trial. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.8`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.8 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.8/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.8 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.8/report-r3.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.8 report] ~/dev/utils/skills/builds/sk-4wr.8/report-r3.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Evidence for trial checks 2, 3, 5 and 6 in skills/dispatch/trial.md, from real chat sessions in a scratch repo and scratch Herdr space, with the owner's lines sent verbatim. The owner chose this (docket question sk-q-43cd41079ca2061c): "I prove 2, 3, 5 and 6 myself with scripted runs of real chat sessions in a scratch Herdr space, sending your lines verbatim, and close the trial on that evidence plus 1 and 4." Check 1 already passed (note on sk-4wr.8). Check 4 is the coordinator's; do it too if your scratch pair makes it cheap.

You produce evidence and a draft of the Result lines; the coordinator fills trial.md, writes the README section and closes the epic.


## This round
Check 4 of skills/dispatch/trial.md in a fresh scratch pair, and check 2's hold on approved work. Round 2 (report-r2.md) proved 3 and 5, the stop barrier of 2, and showed 6 cannot be proven by a stand-in. Coordinator accepted those results.


## Read first
- ~/dev/utils/skills/builds/sk-4wr.8/report-r2.md
- builds/sk-4wr.8/report-r2.md and trial-evidence/; trial.md checks 2 and 4


## Tickets
sk-4wr.8. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- None: this is a live trial, not code. `verify-before-claiming` applies to every Result line: each one quotes its evidence command output.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0599ebe9bdf8fc727a8135bc35c2a176893e81e9: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Same authorization as round 2: one new scratch repo under /tmp/claude-1000/s/742344700520/scratchpad/, a Pi pair (`--agent pi --chat-agent pi`), labelled helpers, remove everything you start and list it.
- Check 4: start the scratch pair, close only the scratch chat, then start one scratch build (Pi, ticket label = a scratch ticket) whose task is to send the scratch coordinator a real undecided question meant for the owner, in the brief's `[<ticket> question]` form. PASS when `hc read <scratch coordinator>` shows the request and `docket question ls` in the scratch repo shows exactly one new open question for that ticket, with chat still closed. Do not answer the question.
- Check 2 hold: the round-2 stop failed to hold because the scratch ticket had no Go. Docket go marks are owner-only, so do not set one. Instead capture the exact `docket hold` refusal for an un-Go'd ticket (run the same command instruct.py ran and save stderr), so the coordinator can state why the hold did not happen. Do not repeat the whole check 2.
- docket owner verbs (answer, go, step done, approve) are not yours, even in scratch.


## Scope and boundaries
- Allowed writes: the scratch repo, your report, builds/sk-4wr.8/trial-evidence/ (new files 4*.log, 2-hold.log).
- No pushes; no real docket records.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.8 devserve up`; otherwise use the launch owner pairtrial. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Draft Result line for check 4 (PASS/FAIL with evidence), and the saved `docket hold` refusal text.
- Cleanup listed and verified as in round 2.
- Report: Summary, Evidence, Merge Danger, `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
