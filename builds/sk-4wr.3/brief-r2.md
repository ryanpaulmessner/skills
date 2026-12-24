# Brief: sk-4wr.3

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/piturnend on feat/sk-4wr.3-pi-turn-end. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.3`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.3 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.3/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.3 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.3/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.3 report] ~/dev/utils/skills/builds/sk-4wr.3/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Round 2: `node pi/house-guard/test.ts` passes whoever runs it. Today it fails when the coordinator runs it as a publish gate.


## This round
Fix round 1 after the publish gate failed on commit 911f437 (merged with main). One Important finding: the test file is not hermetic about the caller's Herdr identity.


## Read first
- ~/dev/utils/skills/builds/sk-4wr.3/report.md
- builds/sk-4wr.3/gate-fail-1.log in the main checkout: 9 FAILED. Every failure is an "allow" case answered `BLOCKED: coordinator-only: write an instruction note on the ticket instead` (git push with a matching refspec, `hc rm t7`, `docket close`, `docket hold`).
- Cause: the gate ran from the coordinator's terminal (role=coordinator) with the build worktree as the working folder. The live shell guard reads `$HC_TERMINAL_ID`, sees a coordinator outside its main checkout, calls that a conflict and refuses the coordinator-only commands. In your own session (ticket label, no role) the same cases passed. Your round 1 report already fixed this for one fixture ("an inherited terminal ID with no hc on the fixture PATH caused 34 role refusals").
- pi/house-guard/test.ts: how each case builds its environment


## Tickets
sk-4wr.3. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: reproduce first. Run the suite with a role-like identity to see the 9 failures, for example with `HC_TERMINAL_ID` set and a fake `hc` first on PATH that answers `get` with a live terminal labelled `role=coordinator` whose cwd is some other folder. Do not label any real session.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against b2434b2d4bdd4f8a9455372321b049a0097e4345: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Every case that is not about roles runs with the caller's Herdr identity removed (no `HC_TERMINAL_ID` reaching the hooks), set once where the suite builds its environment, not per case.
- Cases that are about roles supply their identity explicitly through a fake `hc`, as your role refusal case does.
- The suite must pass in all three situations: no Herdr at all; a build session (ticket label); a coordinator running it from a worktree. Show all three in the report (the last two with the fake `hc`).
- No change to index.ts unless the reproduction shows a real defect there.


## Scope and boundaries
- Allowed: pi/house-guard/test.ts (and live.py only if it has the same leak). Nothing else.
- Never edit anything under ~/.claude/hooks, ~/dev/dotfiles or ~/.pi. Do not label any session with a role.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.3 devserve up`; otherwise use the launch owner piturnend. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.3/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The 9 failures are reproduced, then `node pi/house-guard/test.ts` prints `all ok` under the three identities above.
- `python3 scripts/check.py` passes; one more commit.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
