# Brief: sk-nda.20

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-scratchrm on feat/sk-nda.20-scratch-terminals. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.20 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.20/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.20 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.20/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
After `closeout.py retire`, no terminal a build started for its ticket is left behind, and the coordinator removes none by hand.


## Read first
- AGENTS.md; `docket show sk-nda.20` in the main checkout
- skills/dispatch/scripts/closeout.py (`terminals`, `remove_terminals`) and test_closeout.py
- skills/dispatch/brief-template.md (Standing rules), skills/dispatch/closeout.md (the retire step)
- `hc --skill`: labels on `hc run`, `hc ls --all --label`, what `hc ls` JSON omits, `hc rm`


## Tickets
sk-nda.20. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of closeout.py with the fake `hc` the existing tests use.
- `writing-for-agents` for the one brief-template line; no fresh-session runs needed for it.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 7045f8a958c885f84d84961c8760812a04850057: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- A build labels every terminal it starts with both `ticket=<id>` and `scratch=1`. One line in the brief template's Standing rules; keep the existing rule that builds never remove terminals.
- retire, in its existing remove-terminals step: besides the build terminal and its children, find every terminal with both labels for the loop's primary ticket (`hc ls --all --label …`, confirming labels with `hc get` since `hc ls` JSON omits them). Finished ones are removed. A live one makes retire refuse with one line naming it, before anything is removed. A terminal lacking either label is never touched. The step's `ok` line lists what was removed.
- The build's own terminal carries `ticket=<id>` but not `scratch=1`; it is handled as today.
- No sweep of old unlabelled terminals.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py and test_closeout.py; skills/dispatch/brief-template.md (one line); skills/dispatch/closeout.md (a clause). skills/dispatch/SKILL.md is at 9,788 of 9,800 bytes: do not grow it.
- Label your own scratch terminals as this brief's rule says, so this ticket's retire is the real check.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.20 devserve up`; otherwise use the launch owner skills-scratchrm. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.20/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, each failing first: labelled finished terminals removed and named in the `ok` line; a live labelled terminal refuses and nothing is removed; a terminal with only one of the labels is untouched; retire with no scratch terminals behaves as before.
- Real check: start one harmless labelled scratch terminal (`sleep 1`) in a scratch space, leave it finished, and name its address in the report; the coordinator's retire of this ticket must remove it.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
