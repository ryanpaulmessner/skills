# Brief: sk-nnk

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/onelaunch on feat/sk-nnk-one-launch. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-nnk`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-nnk --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nnk question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-nnk/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-nnk images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-nnk/report.md, not inside this worktree. Then run `hc send t75 "[sk-nnk report] ~/dev/utils/skills/builds/sk-nnk/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator launches a build with one command and one file, and sends a fix round with a file that holds only the findings.


## Read first
- AGENTS.md; `docket show sk-nnk`
- skills/dispatch/scripts/launch.py (prepare, fill, start, round, design) and test_launch.py
- skills/dispatch/SKILL.md (the launch and round lines) and the brief template the script fills
- builds/sk-4wr.5/brief-r2.md and builds/sk-4wr.3/brief-r2.md as examples of what a coordinator writes for a round today: eight headings, most of them repeated from round 1


## Tickets
sk-nnk. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the launch.py command line, with the fakes test_launch.py already uses for `hc`, `docket` and git.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against cdb39a6495b28485c0345c34c496b928da5f74f4: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- New verb `launch.py go <ticket> --name <build> --branch <branch> --model <model> --from <fills file>` (plus the options prepare already takes: `--also`, `--self`, `--design`). It runs prepare, fill and start in order and stops at the first failure with the same message that step prints today and nothing later attempted. The owner said "one launch command taking the brief file"; pick a different verb name only if `go` collides with something.
- Every check prepare, fill and start make today still runs, in the same order: capacity, Go, design, the stop guard, startup confirmation. No new behaviour, no skipped check.
- The separate verbs stay and stay documented in `--help` as the recovery path (a failed start after a good prepare is retried with `start`).
- `launch.py round <ticket> --from <findings file>` creates the next brief, fills it and sends it, in one command. The findings file needs only `## This round` (it may also hold `## Decisions already made` and `## Done when`). Every other section is copied from the ticket's previous brief unless the file supplies it. `## Goal` carries over unless supplied. Without `--from`, `round` behaves as today.
- A round file that supplies no `## This round` is refused with a message naming the heading.
- SKILL.md: replace the launch and round lines with the one-command forms; keep it under its 9,000 byte cap (about 8,280 now).
- Running sibling: sk-4wr.8 (`pairtrial`) is editing skills/dispatch/chat.md and adding skills/dispatch/trial.md. Do not touch either.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, test_launch.py, the launch and round lines in skills/dispatch/SKILL.md.
- Tests use fakes or scratch repos with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME. Launch no real build; create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nnk devserve up`; otherwise use the launch owner onelaunch. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nnk/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: `go` runs the three steps and reports the terminal address; a failure in fill leaves a prepared worktree and prints how to continue; `round --from` with only `## This round` produces a complete brief-rN whose other sections equal the previous brief's, and reaches the live build; a supplied section replaces the carried one; a missing `## This round` is refused; the old verbs behave as before.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass. Skip the Python 3.9 run; publish runs it.
- This is a small change: write your report as the pull request body in the `pr` skill's shape (Summary, Evidence, Merge Danger), with one short "Review notes" section after it for findings and anything not verified.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
