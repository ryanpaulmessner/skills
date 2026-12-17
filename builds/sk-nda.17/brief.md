# Brief: sk-nda.17

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-focusonly on feat/sk-nda.17-focus-expect. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.17 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.17/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.17 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.17/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The docket window can bring a repo's coordinator to the front with one call that can never start a session: `coordinator-start --focus --expect ADDRESS REPO`.


## Read first
- AGENTS.md; `docket show sk-nda.17` in the main checkout (the contract is there, word for word from the docket coordinator)
- skills/dispatch/scripts/coordinator-start and test_coordinator_start.py (fake `hc` and `herdr-app` on PATH)
- `hc --skill` and `herdr-app --skill` for the focus call and its failure output


## Tickets
sk-nda.17. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam with fake `hc` and `herdr-app` on PATH, as the existing test does. Assert on exit code, exact stdout, a single stderr line, and that no `hc run` call is recorded in any --expect case.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 56a414a7e5466a8742f565b36473595ded13cf25: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Contract: `coordinator-start --focus --expect ADDRESS REPO` focuses exactly ADDRESS and starts nothing. Stdout on success: `<repo>: focused ADDRESS` where <repo> is the main checkout's folder name, as the existing lines print it. Non-zero exit with one stderr line when: the terminal does not exist or is not live; it is not that repo's coordinator (label role=coordinator and cwd equal to REPO's main checkout); the Herdr app cannot be reached; the focus call fails.
- `--expect` without `--focus` is a usage error (exit 2 from the argument parser).
- Without `--expect` nothing changes, including today's behaviour of `--focus` when the app is unavailable. Do not "fix" that path here; docket only relies on the --expect path.
- Exit codes: 0 focused; 1 any refusal above; 2 usage.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its test; one sentence in skills/dispatch/SKILL.md or launch.md only if a reader needs it (SKILL.md is 9,744 bytes and must stay under 9,800).
- Never start a real coordinator (a Claude session) and never focus or touch a terminal you did not create, except the one real check below.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.17 devserve up`; otherwise use the launch owner skills-focusonly. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.17/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, each failing first: success line; terminal gone; terminal finished; wrong repo; not labelled coordinator; app unreachable; focus call fails; --expect without --focus; plain start, reuse and --focus without --expect unchanged.
- Real check, read-only apart from focus: run `skills/dispatch/scripts/coordinator-start --focus --expect t0zzz /home/rpmessner/dev/utils/skills` (a made-up address) and show it exits non-zero with one line and that `hc ls --label role=coordinator` lists the same terminals before and after. Do not focus the real coordinator yourself; the coordinator does that check.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
