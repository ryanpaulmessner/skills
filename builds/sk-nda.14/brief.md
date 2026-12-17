# Brief: sk-nda.14 (and sk-nda.15)

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-approved on feat/sk-nda.14-approved-check. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.14 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.14/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.14 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.14/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Two pieces of hand work leave the coordinator's loop. Before a merge, one command checks the owner's recorded accept for the build's pull request and prints the exact merge command. Before a launch, one command fills a brief's blanks from one file.

## Read first
- AGENTS.md; `docket show sk-nda.14` and `docket show sk-nda.15` in the main checkout
- skills/dispatch/scripts/closeout.py (the approval check inside retire), launch.py (prepare, the leftover-blank check in start), their tests, skills/dispatch/closeout.md step 6 and launch.md
- skills/dispatch/brief-template.md (the blank names)

## Tickets
sk-nda.14 and sk-nda.15. Start with `docket update <id> --status in_progress` for sk-nda.14 only in /home/rpmessner/dev/utils/skills; the coordinator holds sk-nda.15 against it.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam: temporary repos with a bare remote, fake `gh`, `hc`, `devserve`; loop records written by `launch.py` itself; real `docket` in a scratch repo wherever document paths matter.
- `writing-for-agents` for the few lines of skill text.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 467b72a5785db2c3b785bb93bc57a4b13f0edd36: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- sk-nda.14: `closeout.py approved <ticket> [--approved-in-chat]`. It reuses retire's approval check (one function, not a copy): find the branch's open pull request; require an answered accept whose pull URL equals it. Exit 0 and print two lines: `approved <url>` and the exact command `gh pr merge <number> --merge`. Exit 2 naming what is missing: no pull request, no answer, declined, wrong URL. A pull request that is already merged exits 0 with `already merged <url>` and no command. It never merges anything itself: the guard requires the merge typed as a single plain command.
- sk-nda.15: `launch.py fill <ticket> --from <file>`. The file has one `## <blank name>` section per blank, names exactly as in the brief's blank markers (see brief-template.md). Every blank in the brief must be supplied and no unknown section given; otherwise exit 2 listing the missing and unknown names, brief unchanged. A section's text replaces its marker line verbatim. Refuses a self record (no brief) and a brief with no blanks left. `start`'s leftover-blank check stays.
- Output style: one line per step or result, as closeout.py does now.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py, launch.py, their tests; skills/dispatch/closeout.md (step 6) and launch.md, a few lines each. SKILL.md unchanged.
- Never run these commands against the real main checkout, remote or terminals from tests.
- No sibling build is running in this repo.

## Browser checks
None for this ticket.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, each failing first. approved: accept present prints both lines; no answer, declined and wrong URL each exit 2 with the reason; already merged; `--approved-in-chat` for a repo outside docket's config; retire's own approval tests still pass through the shared function. fill: all blanks filled then `start` passes its blank check; a missing section and an unknown section each exit 2 and leave the brief byte-identical; a self record refuses.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block: the exact `closeout.py approved` command the coordinator should run for this build's own pull request and what it prints. Then send the report path as specified above.
