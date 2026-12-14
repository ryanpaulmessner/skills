# Brief: sk-nda.10

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-steps on feat/sk-nda.10-owner-steps. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.10 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.10/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.10 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.10/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator that needs the owner to do something only he can do records it as a docket step, knows what to verify when the step comes back done, and step records are published and reconciled like other records.

## Read first
- AGENTS.md; `docket show sk-nda.10` in the main checkout, including its note about steps/
- `docket step --help` and each subcommand's `--help`, `docket hold --help`, on the installed docket: describe only what is installed
- skills/tickets/SKILL.md; skills/dispatch/SKILL.md (Owner asks, Go queue, Wake-ups); skills/dispatch/closeout.md
- skills/dispatch/scripts/sync-main.py and closeout.py (the managed folders) with their tests
- A real step record: /home/rpmessner/dev/utils/skills/steps/ (read only)

## Tickets
sk-nda.10. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: baseline first. Fresh sessions: interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session` on a scratch copy of the two skill files, same prompt before and after, 5 each, no scenario commands executed. Stop each with `hc kill`; list addresses in the report.
- `tdd` for the script change, in temporary repos as the existing tests do.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 33ae0370a9589dae2c6aa31621ffa1df7d094425: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Three kinds of ask, one place each: a decision -> `docket question new`; an action only the owner can take -> `docket step create` (with `--then` saying what resumes); a pull request -> neither, the Pull requests screen. `docket hold --waits-on owner` is no longer the instruction for owner actions; say what a hold is still for (waiting on a ticket, or on a fact), using what the installed help supports.
- Wake-ups table gains `[docket step <id>] done` (and cannot-do, if the installed docket sends it): read `docket step show <id> --json`, verify the result yourself where it can be verified, then resume the ticket named in `then`.
- steps/ joins tickets/, questions/ and builds/ as a managed folder in sync-main.py and in closeout.py records.
- Rewrite, do not append: the old owner-hold sentence is replaced, not left beside the new one.

## Scope and boundaries
- Allowed: skills/tickets/SKILL.md, skills/dispatch/SKILL.md (Owner asks, Wake-ups, the hold sentence in Go queue; must stay under 9,800 bytes), skills/dispatch/closeout.md if it names the managed folders, sync-main.py, closeout.py and their tests.
- Never create, answer or finish a step, question or hold in this repo; use a scratch docket repo for probes.
- A sibling build, skills-joinspace (sk-nda.11), edits skills/dispatch/scripts/coordinator-start: stay out of it.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.10 devserve up`; otherwise use the launch owner skills-steps. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.10/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Fresh sessions before and after, 5 each: told 'the next move is the owner running <command> on his machine', the session writes a `docket step create` command (after), not a hold or question; and given a `[docket step x] done` line it reads the step and verifies before resuming. Target 5 of 5 on both after.
- Tests, failing first: a local steps/ file identical to the merged copy is dropped by sync-main, a newer one kept; records publishes steps/.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py` (budget not higher), `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
