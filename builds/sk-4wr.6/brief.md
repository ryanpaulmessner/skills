# Brief: sk-4wr.6

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/coordclaim on feat/sk-4wr.6-coordinator-claims. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.6`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.6 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.6/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.6 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.6/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.6 report] ~/dev/utils/skills/builds/sk-4wr.6/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Build work does not depend on the chat session: the coordinator, not the build, claims the ticket, and a build can go from launch to retirement with only the coordinator present.


## Read first
- AGENTS.md; `docket show sk-4wr.6` and `docket show sk-4wr`
- builds/sk-rep/plan.md section 1 (writer table: "Claim or update work status: Coordinator") and section 4 (Retire)
- skills/dispatch/brief-template.md line 30 (the build is told to run `docket update <id> --status in_progress`)
- skills/dispatch/scripts/launch.py `start` and `confirm` (startup confirmation), `check_round_pickup`; test_launch.py, test_try_it_brief.py
- skills/dispatch/scripts/closeout.py `owner_ask` and retire (already file questions, steps and holds directly as the coordinator)
- `docket ready --help`, `docket stalled --help` (read only): how pickup states `unclaimed`, `building`, `turn_ended` are derived


## Tickets
sk-4wr.6. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the launch.py command line with the fake hc/docket in test_launch.py.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cf1a5554677fbb079008be4f261988574206150: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- After `launch.py start` confirms native startup of a first launch, launch.py itself runs `docket update <id> --status in_progress` for the primary ticket and each `--also` ticket that is unclaimed. A failed startup claims nothing. A fix round (resume) changes no status.
- The brief template stops telling the build to claim: that line becomes a statement that the coordinator has claimed the tickets and the build changes no ticket status.
- If the claim command fails after a confirmed start, the launch is still recorded as launched and the refusal says which ticket to claim by hand; never relaunch.
- Check what else in the build-facing text makes a build write ticket records (notes, tickets, questions) and report each one found; change only the claim here.
- Retirement and lessons: verify by reading, and say in the report, that every record retire writes is written by the coordinator's own command with no chat session involved. If something does depend on another session, report it; do not redesign retire.
- Siblings running now: sk-4wr.2 (coordinator-start, orient), sk-4wr.4 (new ask.py, closeout.py `owner_ask`), sk-4wr.7 (closeout.py publish and approved paths). Stay out of closeout.py and coordinator-start.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, test_launch.py, test_try_it_brief.py, skills/dispatch/brief-template.md, and at most one line in skills/dispatch/SKILL.md or launch.md if it describes the claim.
- Tests use fakes only. Start no real sessions.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.6 devserve up`; otherwise use the launch owner coordclaim. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.6/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: confirmed first launch claims primary and `--also` tickets once each; failed startup claims none; resume claims none; claim failure after start is reported without a relaunch; the generated brief no longer tells the build to claim.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
