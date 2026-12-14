# Brief: sk-nda.8, sk-nda.9

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-selfclose on feat/sk-nda.8-self-closeout. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.8/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.8 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.8/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator can publish and clean up a small change it made itself, with the same checks as a build's; close-out output reads as one line per step; and a corrected pull request body reaches the pull request without hand work.

## Read first
- AGENTS.md; `docket show sk-nda.8` and `docket show sk-nda.9` in the main checkout (incidents and acceptance)
- skills/dispatch/scripts/closeout.py, launch.py and their tests (table plus pure step; the integration test that writes its loop record with `launch.py prepare`); skills/dispatch/closeout.md and launch.md
- What the hand path looked like: pull requests 43 and 46 in this repo (`gh pr view 43`, `gh pr view 46`)

## Tickets
sk-nda.8, sk-nda.9. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam: real git in temporary repos with a bare remote, fake `gh`, `hc`, `docket`, `devserve` on PATH, as the existing tests do. Every loop record in a new test is written by `launch.py` itself.
- `writing-for-agents` for the few lines of skill text.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 191fbb68837ee6b6196ce58869cd36c1ee470985: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- sk-nda.8: `launch.py prepare <ticket> --self --name <name> --branch <type/ticket-slug>` creates the worktree and branch and writes a loop record marked `- Author: coordinator` with no brief and no terminal; it prints the worktree path. `launch.py start` refuses on such a record. `closeout.py publish` works on it unchanged except that the report is not required (the pull request body is); `closeout.py retire` skips the terminal steps only when the record says `Author: coordinator`, and a build record with a missing Terminal still refuses. Gates stay required. A ticket that already has a build record keeps its documents: a second change for the same ticket uses the next round's paths (`docket doc path ... --next`), never overwriting.
- sk-nda.9: each step prints one line: step, target, result. Output of child commands (docket, hc, gh, git, the gates) is captured and shown only when that step fails; the pull request URL and the owner line still print. `publish` rerun for a branch with an open pull request: if builds/<ticket>/pr.md in the main checkout differs from the branch copy, it commits the new copy, pushes, and updates the body with `gh pr edit --body-file`; it never creates a second pull request.
- `--also` tickets: publish and retire act for the primary; retire closes or keeps every ticket in `Tickets` with the same reason, unless `--only-primary` is given.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, closeout.py, their tests; skills/dispatch/launch.md and closeout.md (a few lines each); SKILL.md only if a pointer must change (it must not grow past 9,800 bytes).
- Never run these commands against the real main checkout, remote or terminals from tests. The coordinator closes out this build with them as the live check.
- No sibling build is running in this repo.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.8 devserve up`; otherwise use the launch owner skills-selfclose. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, each seen failing first: self record prepare/publish/retire happy path; start refuses a self record; a build record with no Terminal still refuses retire; second change for a ticket does not overwrite the first's documents; quiet output on success (assert the exact lines) and child output present on a failing step; changed pr.md updates the existing pull request with exactly one `gh pr edit` and no create; `--also` tickets closed by retire.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, and `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
