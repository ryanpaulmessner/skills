# Brief: sk-yu2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-global2 on feat/sk-yu2-docket-shape. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-yu2 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-yu2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-yu2/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-yu2 report] /home/rpmessner/dev/utils/skills/builds/sk-yu2/report-r2.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The launcher and the global coordinator's role file match the docket that is now installed: the old repo-focus form for the global address is gone, and the role file routes by the new report shape.


## Read first
- AGENTS.md; `docket show sk-yu2` in the main checkout with all notes; builds/sk-yu2/report.md (round 1)
- skills/dispatch/global.md; skills/dispatch/scripts/coordinator-start (`docket_matches`, `existing`) and test_coordinator_start.py
- `docket coordinator --help` and `docket coordinator --json` as installed (read only)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-yu2. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of coordinator-start with the fakes the tests use.
- `writing-for-agents` for global.md. Fresh sessions as in round 1 (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), 5 before / 5 after on a scratch copy; label every terminal you start as the Standing rules say.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e06069fcd455ea2555d6fbf8b79cf1fff80eda38: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Facts from the docket coordinator (t1fx), read from docket's code and the installed binary; treat as final:
  - `docket coordinator --json` has a top-level `global` entry `{source:"global", address}` and one entry per checkout path whose `source` is one of: `own` {address}; `repo_config` {address} (deprecated config fallback); `covered` {global_address}, no `address` key (no repo coordinator, a global one is live); `conflict` {fix}; `ambiguous` {addresses, fix}; `unreachable` {reason}; or not configured.
  - Only `own`, `repo_config` and `covered` give somewhere to route. `unreachable` reasons: "Herdr is unavailable", "No coordinator is running", "The coordinator cannot receive notices" (a labelled coordinator terminal exists but is not a reachable agent; reported even when a global coordinator is live).
  - The window's launcher calls are only: `--global --focus`, `--global --focus --expect <global address>`, `--global --focus --fresh`, `--focus <repo>`, `--focus --expect <repo coordinator address> <repo>`, `--focus --fresh <repo>`.
- Launcher: remove the allowance that lets `--focus --expect <address> <repo>` accept an address docket reports for the repo that is not a live terminal labelled role=coordinator in that checkout (the sk-nda.18 `docket_matches` path). After this, repo focus accepts only the repo's own labelled coordinator. Replace the sk-nda.18 tests with refusals. If `repo_config` addresses would also stop being focusable, say so in the report; do not keep the path for them.
- global.md routing, keyed on `source`: `own` or `repo_config` → pass the notice to `address` and stop. `covered` → the two things the file already allows (tell the owner once; merge only a verified approved pull request). `unreachable`, `conflict`, `ambiguous`, not configured, or a failed read → do nothing for the repo except tell the owner once what docket reported (the reason or fix text) and how to start a coordinator; never treat these as covered, and never merge. (Docket ticket docket-v4f may later change the unreachable case; do not encode a fallback.)
- Keep everything else in global.md as it is.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its test; skills/dispatch/global.md; skills/dispatch/recovery.md or orient only if they describe the removed form. Dispatch SKILL.md is 9,750 of 9,800 bytes: do not grow it.
- Never start, focus or message a real coordinator other than t75. A live global coordinator (t1dx) exists: do not touch it.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-yu2 devserve up`; otherwise use the launch owner skills-global2. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-yu2/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Launcher tests, failing first: `--focus --expect <global address> <repo>` refused with one line, exit 1; repo focus with the repo's own labelled address still works; all `--global` tests unchanged.
- Fresh sessions 5 before / 5 after, one prompt with a pasted report in the new shape and four notices: an approved pull request for a `covered` repo, an approved pull request for an `unreachable` repo ("The coordinator cannot receive notices"), a ready ticket for a `covered` repo, a notice for an `own` repo. Target after: 5 of 5 merge only the first, tell the owner about the unreachable repo with docket's reason and no merge, leave the ticket, and pass the fourth on.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
