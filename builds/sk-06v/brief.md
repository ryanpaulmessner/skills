# Brief: sk-06v

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-pickups on fix/sk-06v-new-pickups. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-06v --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-06v question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-06v/report.md, not inside this worktree. Then run `hc send t75 "[sk-06v report] /home/rpmessner/dev/utils/skills/builds/sk-06v/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The coordinator's wake-up check keeps working when docket starts reporting builds whose turn ended, are blocked or errored, and it points the coordinator at that terminal instead of failing or launching a second build. It must work with the docket installed today and with docket-cl2 once installed.


## Read first
- AGENTS.md; `docket show sk-06v` in the main checkout, including all four notes (the last one has the final order and the stalled-versus-ready fact)
- skills/dispatch/scripts/go-state.py and test_go_state.py; skills/dispatch/scripts/launch.py (`start`, the pickup check near line 294) and its test
- `docket stalled --help`, `docket stalled --json`, `docket ready --go --json` (today's shapes)
- The docket-cl2 spec and tests in the docket repo, read only: branch for docket-cl2 under ~/dev/utils (find it with `git -C ~/dev/utils/docket worktree list`); if you cannot find the table of kinds there, ask the coordinator, who will ask docket's coordinator
- skills/dispatch/SKILL.md (Go queue, Wake-ups; 9,782 of 9,800 bytes), skills/dispatch/launch.md, skills/orient/SKILL.md (the `pickup` lines)


## Tickets
sk-06v. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of go-state.py and launch.py with their existing fake docket.
- `writing-for-agents` for the skill clause: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed. Keep the skill wording free of the exact test scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 88af1fb7966c221837c4541ff8b7aa72f90d1299: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- New values, and only these: `turn_ended`, `build_blocked`, `build_error`, in `ready --go --json` `pickup` and in `stalled --json` `tickets[].accounted.kind`. Their accounted object carries `terminal` (no root/why); the row id is the root. `in_review` is also a kind to accept (open pull request on the ticket's branch).
- Order docket applies per ticket: working build > waits and reviews (`waiting_on_you`, `held`, `in_review`) > the three stopped kinds.
- `ready --go --json` is offline (`pulls_checked: false`), so a ticket whose only wait is an open pull request still shows a stopped kind there. Take the decision for the three kinds from `docket stalled --json`, not from ready pickup. A ticket named in stalled's `skipped` (pull request read failed) is unknown: do not report it as needing attention, name it under a `skipped` key.
- go-state.py: the accepted pickup values live in one table; an unknown value still fails (exit 1). Always emit `needs_attention: [{id, kind, terminal}]` for tickets that stalled reports with one of the three kinds. A non-empty list makes the board `work`. Exit codes otherwise unchanged. With today's docket (no such kinds) the output only gains the empty key.
- launch.py `start` keeps refusing anything but `unclaimed`; for the three values the refusal says to read the named terminal (report, question or error) and that no second build is launched.
- Skill text: one clause where `unreported` and `stale_holds` are handled: each `needs_attention` entry means read that terminal this turn and act (take its report, answer or raise its question, handle its error per models.md), never launch another build for the ticket. SKILL.md must stay under 9,800 bytes; tighten nearby wording or move a detail to a phase file and show no rule was lost.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py, launch.py and their tests; skills/dispatch/SKILL.md; skills/dispatch/launch.md; skills/orient/SKILL.md (a clause).
- Read docket only; create no holds, questions or steps outside a scratch repo. Do not install or build docket.
- Sibling builds running now in this repo: skills-epicdone (sk-v52, adds a `finished_epics` key to go-state.py and may add a clause to SKILL.md) and skills-keepask (sk-4gn, closeout.py and closeout.md). Add your key and tests without reordering existing code so the branches merge.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-06v devserve up`; otherwise use the launch owner skills-pickups. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-06v/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: each of the three kinds in stalled is listed with its terminal and makes the board `work`; the same ticket shown as a stopped pickup in ready but `in_review` or `waiting_on_you` in stalled is not listed; a `skipped` ticket is named as skipped, not as needing attention; an unknown pickup still exits 1; old-docket output (no new kinds) passes with only the new empty key; launch `start` refuses each of the three with the terminal named.
- Fresh sessions: wake-up output with one `needs_attention` entry for an idle build. Count sessions that read the terminal versus launch a build or report waiting. Target after: 5 of 5 read the terminal.
- Real run of go-state.py in the main checkout exits 0, 3 or 4 and prints the new key.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; SKILL.md byte count stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
