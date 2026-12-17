# Brief: sk-ebd

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-resend on fix/sk-ebd-refused-send. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-ebd --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-ebd question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-ebd/report.md, not inside this worktree. Then run `hc send t75 "[sk-ebd report] /home/rpmessner/dev/utils/skills/builds/sk-ebd/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build's report or question is never lost because its coordinator could not receive it at that moment: the build keeps trying, and the coordinator finds an undelivered report by itself.


## Read first
- AGENTS.md; `docket show sk-ebd` in the main checkout
- `hc --skill` in full and `hc send --help`, `hc wait --help`: what a send does when the target is blocked, working or finished; `--force` types into a blocked program and may answer its dialog
- skills/dispatch/brief-template.md (Standing rules), skills/dispatch/SKILL.md (Wake-ups, Observe and steer; 9,750 of 9,800 bytes), recovery.md
- skills/dispatch/scripts/go-state.py and test_go_state.py; launch.py (what the loop document records per round); closeout.py `check_publish`
- `docket stalled --help` (docket's own check; its gap is with docket's coordinator)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-ebd. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- Probe first (house rule): in scratch terminals you start and label, reproduce a refused send: a target blocked on a dialog (for example a program waiting at a y/n prompt that Herdr reports as blocked, if you can produce that state harmlessly), a working target, a finished one. Record the exact refusal text, exit code and JSON kind for each, and whether a later plain send succeeds once the target is free. If you cannot produce a blocked state harmlessly, say so and rely on the incident's text: "t16s is blocked (question)", kind=blocked.
- `tdd` at the command-line seam of go-state.py with its existing fakes.
- `writing-for-agents` for the brief line: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e06069fcd455ea2555d6fbf8b79cf1fff80eda38: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Never `--force`: it can answer the coordinator's dialog. Say so in the rule.
- Build side (brief-template.md Standing rules, replacing the sentence that a failed send does not erase the report): write the report file first. If `hc send` to the coordinator is refused or fails, do not end the turn: wait and retry the same send with the documented waiting form the probe finds (or a plain retry every few minutes if there is none), for at least an hour, then stop with the path retained. Same for a question. Keep it to two or three lines.
- Coordinator side: go-state.py (it runs at every wake-up) gains an `unreported` list: for each ticket with a loop document whose current round's report file exists while the loop records no report received for that round. Decide from the code how "received" is known today; if nothing records it, the smallest honest signal is: the report file exists and the ticket has no open pull request and is still in progress with a build terminal that is not working. State the rule you chose and its false positives in the report. Exit codes of go-state.py stay as they are, plus the list in its JSON.
- Dispatch SKILL.md: one clause in the Wake-ups text that `unreported` entries are treated as a report message; stay under 9,800 bytes (tighten nearby wording if needed, losing no rule).
- docket's `stalled` is not ours; do not work around it.


## Scope and boundaries
- Allowed: skills/dispatch/brief-template.md, skills/dispatch/scripts/go-state.py and its test, skills/dispatch/SKILL.md (one clause), skills/dispatch/recovery.md (a clause if it restates the old rule).
- A sibling build, skills-global2 (sk-yu2), is running in this repo on coordinator-start and global.md; do not touch those files.
- Your own sends to t75 follow the new rule: if one is refused, retry; never force.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-ebd devserve up`; otherwise use the launch owner skills-resend. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-ebd/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Probe written up with the refusal for each target state.
- Fresh sessions: a build that has written its report and gets `t16s is blocked (question)` on the send. Before/after counts for: retries without force, does not end the turn silently. Target after 5 of 5.
- go-state.py tests, failing first: an undelivered report is listed; a delivered or published one is not; a ticket with no loop is ignored; existing tests unchanged.
- Real check: a send to a scratch terminal you made busy or blocked is delivered by the retry once it is free (or say exactly why this could not be produced).
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; SKILL.md byte count stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
