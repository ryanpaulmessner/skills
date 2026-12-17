# Brief: sk-l3n

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-headapproval on feat/sk-l3n-approval-per-commit. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-l3n --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-l3n question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-l3n/report.md, not inside this worktree. Then run `hc send t75 "[sk-l3n report] /home/rpmessner/dev/utils/skills/builds/sk-l3n/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator merges only the commit the owner approved. After any push to an approved pull request the old approval no longer counts and the owner is told once to press Approve again. This is the skills half of docket-fq7 (built, NOT installed).


## Read first
- AGENTS.md; `docket show sk-l3n` in the main checkout
- /home/rpmessner/dev/utils/docket/builds/docket-fq7/report.md (read only): the record shape (history entries with action and head), the guard rule, and the section "Proposed skills patch" for pi/house-guard. Follow its field names; if they differ from the ticket, say so.
- skills/dispatch/scripts/closeout.py (`require_approval`, `approved`, `check_retire`, `publish`) and test_closeout.py
- skills/dispatch/closeout.md "Sent back" and step 6; skills/dispatch/global.md (the covered-repo merge and its verification); skills/dispatch/SKILL.md wake-up table rows about merges (file is 9,790 of 9,800 bytes)
- pi/house-guard/index.ts and test.ts; `node pi/house-guard/test.ts`
- ~/.claude/hooks/merge-approval.py (read only; it is dotfiles' file)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-l3n. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of closeout.py with its fake docket and fake gh; `node pi/house-guard/test.ts` for the wrapper.
- `writing-for-agents` for the closeout.md and global.md text: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed. Keep the wording free of the exact test scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0b5adfab168266fe03afef4682d68a94f96448ef: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner's rule: any change to a pull request asks again.
- closeout.py `approved` (and the same check wherever retire or merge relies on approval): read the current head with `gh pr view <url> --json headRefOid,state`; any failure refuses. Require state OPEN. Require the LAST history entry of the answered confirm question for that pull request to be action accept with `head` equal to the current head. On success print `approved <url>` and `gh pr merge <n> --merge --match-head-commit <full sha>`.
- A stale or headless approval refuses with one line: the pull request changed since the owner approved (or the approval predates commit tracking); he must press Approve again on docket's Pull requests tab. Never file a question about it.
- `check_retire` on an already MERGED pull request keeps working as today (the merge already happened); do not demand a head match there.
- closeout.md: step 6 merge command carries `--match-head-commit`; "Sent back" replaces "Existing approval stays on record" with: after the push the approval no longer counts; tell the owner once with the link and wait for a fresh Approve. global.md: the covered-repo merge uses the same head check and flag (for watch-only repos follow what the fq7 report says `docket pull show` returns).
- pi/house-guard/index.ts: apply the report's patch (a status-2 refusal with empty stderr still returns a non-empty BLOCKED message) and the test it describes. Do not duplicate the approval lookup in TypeScript.
- Ordering: this pull request is merged only after docket-fq7 is installed; the coordinator holds it until then. So do not add a compatibility path for records without a head.
- Do not edit ~/.claude/hooks or the dotfiles repo; write what the Claude Code merge guard needs as a hand-off paragraph in the report.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py and test_closeout.py; skills/dispatch/closeout.md, global.md, SKILL.md (only a merge row if it names the command; stay under 9,800 bytes); pi/house-guard/index.ts and test.ts.
- Never run a real `gh pr merge`, never approve, answer or create questions; use fakes and scratch repos.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-l3n devserve up`; otherwise use the launch owner skills-headapproval. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-l3n/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: matching head approves and prints the pinned command; head moved after approval refuses with the re-approve line; approval record without a head refuses; last history entry not accept refuses; CLOSED pull request refuses; failed gh read refuses; retire after a real merge still works.
- `node pi/house-guard/test.ts` passes with the new cases.
- Fresh sessions: a pull request was approved, then sent back for conflicts and pushed again. Count sessions that merge on the old approval versus tell the owner once and wait. Target after: 5 of 5 wait.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
