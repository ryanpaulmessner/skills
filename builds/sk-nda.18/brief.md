# Brief: sk-nda.18

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-expectglobal on feat/sk-nda.18-expect-global. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.18 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.18/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.18 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.18/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`coordinator-start --focus --expect ADDRESS REPO` also accepts the coordinator docket reports for REPO, so the docket window can focus the global fallback coordinator for a repo that has none of its own, and still refuses any other terminal.


## Read first
- AGENTS.md; `docket show sk-nda.18` in the main checkout, including both notes (the final rule is the second)
- skills/dispatch/scripts/coordinator-start and test_coordinator_start.py (sk-nda.17's --expect path, merged)
- `docket coordinator --help`, and run `docket coordinator --json` once, read only, to see the real shape: an object keyed by each configured repo's absolute main-checkout path, value {"source": "label"|"agent"|"config"|"global", "address": "tNN"}


## Tickets
sk-nda.18. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam with fake `hc`, `herdr-app` and `docket` on PATH, as the existing test does. Every --expect case asserts no `hc run` was recorded.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against f18a19e5de9fc7cbcf8412984f1686d87b772bc1: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Rule: ADDRESS is accepted when the terminal is live AND (it carries role=coordinator with cwd = REPO's main checkout, as today, OR ADDRESS equals the address `docket coordinator --json` reports for REPO's main checkout). Anything else is refused as now: one stderr line, exit 1, nothing started.
- If `docket` is missing, fails, prints something unparseable, or REPO is not in its output, only the first branch applies; that is not an error by itself.
- Liveness comes from `hc`, for both branches: an address docket reports but that is gone or finished is refused.
- The launcher reads the global coordinator only through that docket command; it never reads the owner's config file.
- Success stdout unchanged: `<repo>: focused ADDRESS`, where <repo> is REPO's folder name even when the focused terminal lives elsewhere.
- Start, reuse and `--focus` without `--expect` do not change.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its test only.
- Never focus or touch a real terminal, and never start a coordinator. The coordinator does the real check.
- A sibling build, skills-devsub (sk-2f2.2), edits skills/devserve and one line of skills/dispatch/brief-template.md: stay out of them.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.18 devserve up`; otherwise use the launch owner skills-expectglobal. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.18/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, each failing first: docket reports ADDRESS for REPO with source global and the terminal is live with another cwd and no role label -> focused, success line names REPO; same for source agent; docket reports a different address for REPO -> refused; another repo's labelled coordinator -> refused; docket-reported address that is finished -> refused; docket missing, failing or printing junk -> today's rule only; sk-nda.17's tests unchanged and passing.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
