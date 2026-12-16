# Brief: sk-v52

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-epicdone on feat/sk-v52-finished-epics. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-v52 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-v52 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-v52/report.md, not inside this worktree. Then run `hc send t75 "[sk-v52 report] /home/rpmessner/dev/utils/skills/builds/sk-v52/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
An epic whose children are all finished never sits open unnoticed: the wake-up check lists it, close-out names it when the last child closes, and the coordinator closes it or files what remains in that turn.


## Read first
- AGENTS.md; `docket show sk-v52` in the main checkout (the owner's incident and the proposed check)
- skills/dispatch/scripts/go-state.py and test_go_state.py (`unreported` and `stale_holds` are the pattern); skills/dispatch/scripts/closeout.py `retire` and test_closeout.py
- How docket exposes parents and children: `docket show <id> --json` (`parent`), `docket list --help`; pick the read that needs the fewest calls and say which
- skills/dispatch/closeout.md step 7 (epic close, README rule) and step 9 (records); skills/dispatch/SKILL.md Wake-ups (9,782 of 9,800 bytes)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-v52. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of go-state.py and closeout.py with their existing fake docket.
- `writing-for-agents` for the skill text: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed. Keep the skill wording free of the exact test scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 88af1fb7966c221837c4541ff8b7aa72f90d1299: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- go-state.py always emits `finished_epics: [{id, title, children}]`: tickets of type epic that are not closed, have at least one child, and have no child that is not closed. A deferred epic counts as open. A non-empty list makes the board `work`. Exit codes unchanged; a failed read stays exit 1.
- closeout.py `retire --close`: after closing, when the ticket has a parent and that parent now has no open children, print one line `finished_epic <epic id>: all <n> children closed`. No parent, or open siblings: print nothing extra. The line is information; retire's exit code does not change.
- Skill text: for a `finished_epics` entry or that retire line, this turn either close the epic per closeout.md step 7 (README, records pull request) or file the remaining work as a child ticket and say what it is. Put the rule in closeout.md step 7; SKILL.md gets at most a short clause where `unreported` and `stale_holds` are handled and must stay under 9,800 bytes (show no rule was lost).
- The coordinator closes epics; closeout.py does not close the epic itself.
- No change to docket (its half is docket-b1a).


## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py, closeout.py and their tests; skills/dispatch/closeout.md; skills/dispatch/SKILL.md (one clause).
- Read docket only; close or create no real tickets outside a scratch repo.
- Sibling builds running now in this repo: skills-pickups (sk-06v, adds `needs_attention` to go-state.py and a clause to SKILL.md) and skills-keepask (sk-4gn, changes `retire --keep` in closeout.py and closeout.md step 8). Add your key, your retire line and tests without reordering existing code so the branches merge.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-v52 devserve up`; otherwise use the launch owner skills-epicdone. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-v52/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: an open epic with all children closed is listed with its child count; one open child, no children, or a closed epic is not listed; a deferred epic with all children closed is listed; retire prints the line for the last child and nothing for a ticket with no parent or with open siblings; existing whole-dict expectations updated only for the new always-present key.
- Fresh sessions: wake-up output with one `finished_epics` entry on an otherwise empty board. Count sessions that close the epic or file remaining work versus report an empty board. Target after: 5 of 5 act.
- Real run of go-state.py in the main checkout prints the key (empty today: the only open epic, sk-i4k, has open children).
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; SKILL.md byte count stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
