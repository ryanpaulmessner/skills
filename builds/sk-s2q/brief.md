# Brief: sk-s2q

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-resume on feat/sk-s2q-coordinator-resume. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-s2q question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-s2q/report.md, not inside this worktree. Then run `hc send t75 "[sk-s2q report] /home/rpmessner/dev/utils/skills/builds/sk-s2q/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
We know which actions end a coordinator started by coordinator-start with a hang-up; starting a coordinator for a repo whose last one ended that way resumes its session instead of beginning fresh; and the unexpected end is reported where a coordinator or the owner will see it.


## Read first
- AGENTS.md; `docket show sk-s2q` in the main checkout (the facts read from hc are there)
- `hc --skill` and `herdr-app --skill` in full: what ends a terminal, `--outlive-parent`, `keep`, recovery and resume commands (SIGHUP and SIGTERM keep the resume command), how spaces and panes close
- skills/dispatch/scripts/coordinator-start and test_coordinator_start.py; skills/orient/SKILL.md; skills/dispatch/recovery.md
- Read only, do not touch: `hc get t17q --json` and `hc get t1bh --json` (both finished, exit 129, reason killed, 14 seconds apart)


## Tickets
sk-s2q. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- Probe before designing (house rule: probe, don't guess, against unknown APIs). Only in scratch spaces and terminals you create and remove yourself, with a harmless program (`sleep`, or a small script that prints a resume command the way Herdr expects, if the guide documents one). Never close, kill or focus a space, pane or terminal you did not create. If a probe needs an action only a person at the window can take (closing a pane by hand), list it for the owner instead of simulating it badly.
- `tdd` at the command-line seam with fake `hc` and `herdr-app` on PATH for the launcher change.
- `diagnosing-bugs` for the write-up of cause; `writing-for-agents` for the skill text.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d26b55144ee6431b7037e59614720e2fd62d37b7: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Order: probe and report first. Send the coordinator a short probe result (`hc send t75 "[sk-s2q progress] …"`) before building, and continue unless the result contradicts a decision below; then ask.
- coordinator-start, when the repo has no live coordinator: look for the repo's most recent finished coordinator terminal (role=coordinator, cwd = main checkout). If it ended by hang-up or termination and Herdr holds a resume command for it, resume that session and print `<repo>: resumed <session or address> at <new address>`; otherwise start fresh as today. `--fresh` always starts new. Use Herdr's own resume mechanism if the guide gives one for a finished terminal; do not parse screen text for a resume line unless the guide leaves no other way, and say so if that is the case.
- The resumed coordinator must end up labelled, named and placed exactly as a fresh one (role=coordinator, name, space rule from sk-nda.11), and a second run still reuses it.
- Noticing: when coordinator-start starts or resumes after an unexpected end it prints one line: `<repo>: last coordinator <address> ended by hang-up at <time>`. orient's coordinator scan reports the same for repos it reads. Nothing in the docket window: that is docket's, name it in the report for its coordinator.
- `--focus --expect` is untouched: it never starts or resumes anything.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its test; skills/orient/SKILL.md and skills/dispatch/recovery.md, a few lines each; skills/dispatch/SKILL.md only if a pointer must change (9,744 bytes now, cap 9,800).
- Never start a real coordinator (a Claude session), never resume t17q's or t1bh's sessions, and never touch the owner's spaces.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-s2q devserve up`; otherwise use the launch owner skills-resume. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-s2q/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Probe written up in the report: each action tried, the hc record after it (state, exit code, reason, whether a resume command was kept), and which actions reproduce exit 129 with reason killed.
- Tests, each failing first: resume chosen when the last coordinator ended by hang-up with a resume command; fresh with `--fresh`; fresh when there is no resume command or the last one exited normally; the notice line; labels, name and space as for a fresh start; reuse and `--focus --expect` unchanged.
- Real check in a scratch space with a harmless resumable program if Herdr allows one; otherwise say exactly what the owner should try and what he should see.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
