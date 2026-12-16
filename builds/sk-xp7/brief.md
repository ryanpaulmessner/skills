# Brief: sk-xp7

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-guardtests on fix/sk-xp7-guard-tests-approval-record. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xp7 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-xp7 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. Do not build it.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-xp7/report.md, not inside this worktree. Then run `hc send t75 "[sk-xp7 report] /home/rpmessner/dev/utils/skills/builds/sk-xp7/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`node pi/house-guard/test.ts` passes again on main and describes the live behaviour: merge approval comes from docket's single approval record (`docket pull show URL --json`), not from question files. No test in it models the old approval read.


## Read first
- AGENTS.md (the `pi/house-guard/` entry); `docket show sk-xp7` in the main checkout (both the body and the note on the wider scope)
- pi/house-guard/test.ts, mainly the merge section (around lines 390–465: `live`, `questions`, `accepted`, the allow/block lists, the "scratch hook" block with the simulated `block-dangerous-shell.sh`), and index.ts
- The live hooks the test runs against, read only: ~/.claude/hooks/block-dangerous-shell.sh and whatever it calls for merges (they belong to dotfiles; never edit them)
- The contract, read only: `git -C ~/dev/utils/docket show origin/main:docs/specs/pull-approval.md`, section "Contract for the guards"
- How the Python side fakes the same record: skills/dispatch/scripts/test_closeout.py (its fake `docket pull show`)


## Tickets
sk-xp7. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- The failing run is the red: `nice -n 19 node pi/house-guard/test.ts` currently ends `26 FAILED` (306 ok). Keep the list of the 26 and show each passing after.
- `diagnosing-bugs` before changing anything: confirm from the hook's source why each group fails (which command it runs, in which directory, what it expects on PATH) instead of guessing from the messages.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d310159606a8fdb0af46e8b9fc1e27a309f271dc: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Fix the tests, not the guard: the guard blocks correctly today. If you find a case where the live guard's behaviour is actually wrong (allows something the contract refuses, or the reverse), stop and send it as a question; do not encode it as expected.
- Replace the question-file fixtures with a fake `docket` on the test's PATH that answers `pull show <url> --json` per the contract: the exact five-key allow, and the refusals the old cases stood for (no record → approved false, moved head, non-zero exit, malformed output). Keep `gh` faked as it is where the hook still calls it.
- Keep every existing case's intent (allowed forms, blocked forms, moved head, missing head, failed lookup); rename labels that mention questions or history.
- The "scratch hook" block exists to test that a silent exit 2 from a hook still blocks. Keep that purpose; make its simulated hook read the fake record (or something neutral), not `questions.json` history.
- The suite must not depend on the owner's real docket config, real approvals or network. It must never write under a real approvals folder.
- Do not change index.ts or check-file.py unless a test proves a defect; then ask first.


## Scope and boundaries
- Allowed: pi/house-guard/test.ts only.
- No sibling builds are running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xp7 devserve up`; otherwise use the launch owner skills-guardtests. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xp7/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- `nice -n 19 node pi/house-guard/test.ts` → `all ok`, with a count not lower than 332.
- `rg -n "questions.json|history" pi/house-guard/test.ts` shows no approval read from question history.
- The report lists the 26 formerly failing checks with their cause in one line each group, and states which contract refusals the suite now covers.
- `python3 pi/house-guard/live.py` still prints its three lines; `python3 scripts/check.py` and `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
