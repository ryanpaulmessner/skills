# Brief: sk-nda.11

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-joinspace on fix/sk-nda.11-join-caller-space. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.11 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.11/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.11 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.11/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When the owner runs coordinator-start from a shell inside a Herdr space whose title is the repo's name, the coordinator appears in that space, and there is one space with that title, not two.

## Read first
- AGENTS.md; `docket show sk-nda.11` in the main checkout (incident, verified cause, acceptance)
- skills/dispatch/scripts/coordinator-start and test_coordinator_start.py
- `hc --skill` and `herdr-app --skill` in full: how spaces are made, what the `herdr.space` and `herdr.tab` labels do, how `where` is derived
- Live example of the defect, read only, do not touch: `herdr-app ls` shows two spaces titled dotfiles (terminals t16r and t16s)

## Tickets
sk-nda.11. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- Probe before designing (house rule: probe, don't guess, against unknown APIs). Only in a scratch space you create and remove yourself, with `sleep` as the program; never in an existing space. If you cannot create a hand-made space from the command line, say so to the coordinator and ask; do not use the owner's spaces.
- `tdd` at the command-line seam with fake `hc` and `herdr-app` on PATH, as the existing test does.
- `diagnosing-bugs` for the write-up of cause.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 33ae0370a9589dae2c6aa31621ffa1df7d094425: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Join rule: caller terminal known (HC_TERMINAL_ID) and its space's title equals the repo's folder name -> start the coordinator in the caller's space. Otherwise today's behaviour (label space named after the repo).
- Reuse and --focus behaviour do not change. The already-running check stays keyed on role=coordinator plus cwd.
- If the probe shows a new terminal cannot join a hand-made space, stop and send the coordinator the options with a recommendation.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its test; one sentence in skills/dispatch/SKILL.md or launch.md only if behaviour a reader relies on changes (SKILL.md stays under 9,800 bytes).
- Never start a real coordinator (a Claude session) from tests or probes. Never touch spaces or terminals you did not create.
- A sibling build, skills-steps (sk-nda.10), edits skills/tickets/SKILL.md, skills/dispatch/SKILL.md (Owner asks, Wake-ups), sync-main.py and closeout.py: stay out of those sections.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.11 devserve up`; otherwise use the launch owner skills-joinspace. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.11/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Probe result recorded in the report with the exact commands and `herdr-app ls` excerpts before and after.
- Tests, failing first: caller in same-titled space -> the run carries the caller's space; caller in a differently titled space or no caller -> label space as today; reuse unchanged.
- Real check in your scratch space with a harmless program in place of the coordinator command (say how you substituted it): one space with that title afterwards, holding both terminals. Scratch space and terminals stopped; list addresses for the coordinator to remove.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
