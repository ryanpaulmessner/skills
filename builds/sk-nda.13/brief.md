# Brief: sk-nda.13

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-rounds on fix/sk-nda.13-closeout-rounds. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.13 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.13/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.13 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.13/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build that went through a fix round, or a ticket's second change, can be published and retired with closeout.py; every file the commands write passes `docket check`; the merge step's commit passes a conventional-commit hook; and launch.py cannot start a held ticket.

## Read first
- AGENTS.md; `docket show sk-nda.13` in the main checkout, including its notes (document naming and the launch guard)
- skills/dispatch/scripts/launch.py, closeout.py and their tests; skills/dispatch/launch.md and closeout.md
- `docket doc path --help`; try `docket doc path report|loop|pr <ticket> [--next]` in a scratch docket repo to see what it returns
- The real failures are quoted in the ticket; ask nothing of the dotfiles coordinator

## Tickets
sk-nda.13. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam, temporary repos with a bare remote, fake `gh`, `hc`, `devserve`. For document names use the real `docket` in a scratch docket repo (`docket init --prefix …` in a temporary directory), so `docket check` itself judges the files; a fake docket is what let pr-r2.md through.
- `diagnosing-bugs`: reproduce each of the three failures as a failing test before changing code.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 4e8857a1147599d34dfdd60e1f402cd351f16fa0: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Document names: loop.md and pr.md are one per ticket, unsuffixed, rewritten in place (history lives in git); only the report takes -rN. Remove the round-suffixed loop and pr names launch.py invents. A second change for a ticket (`prepare` again, build or --self): refuse while the ticket's recorded build is still live or unretired; otherwise replace loop.md, and take the report path from `docket doc path report <ticket> --next`.
- closeout.py accepts report.md and report-rN.md, and reads the path from the loop record's Report field after checking it is under builds/<ticket>/.
- Merge step: `git merge --no-ff -m 'chore(<ticket>): merge <default branch> into <branch>'` (no merge commit when already up to date, as today).
- launch.py start: besides capacity's next, require pickup == unclaimed for the ticket in `docket ready --go --json`; refuse a held ticket with a line naming `docket release`. (docket-bgn: next lists held tickets.)

## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, closeout.py, their tests; a few lines in skills/dispatch/launch.md and closeout.md. SKILL.md unchanged.
- Never run these commands against a real checkout, remote or terminal from tests; never create holds, questions or steps in this repo.
- A parked build (skills-steps, sk-nda.10) has commits on its own branch touching closeout.py's managed-folder list and sync-main.py: leave those lines alone so its branch merges cleanly.

## Browser checks
None for this ticket; the lines below do not apply.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.13 devserve up`; otherwise use the launch owner skills-rounds. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.13/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, each failing first: a loop whose Report is report-r2.md publishes and retires; after a second prepare the documents are loop.md, pr.md and report-r2.md and real `docket check` reports valid; no file named pr-r*.md or loop-r*.md is ever written; the merge commit subject matches `^chore\(.+\): merge `; start refuses a held ticket and names `docket release`.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
