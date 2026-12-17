# Brief: sk-wrx

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-headless on feat/sk-wrx-headless-launcher. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-wrx --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-wrx question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-wrx/report.md, not inside this worktree. Then run `hc send t75 "[sk-wrx report] /home/rpmessner/dev/utils/skills/builds/sk-wrx/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The docket window can start, reuse or resume a coordinator on a far machine by calling the launcher with no screen: `coordinator-start --headless --json …` returns the terminal's address as JSON and never touches the Herdr app.


## Read first
- AGENTS.md; `docket show sk-wrx` in the main checkout (the contract)
- skills/dispatch/scripts/coordinator-start and test_coordinator_start.py (start, reuse, resume by `session` label, `--fresh`, `--global`, `--focus --expect`)
- `hc --skill`, `hc run --help`, `hc get --help`; `herdr-app --skill` only to know which calls to avoid
- The caller's stand-in, read only: the docket-4bo.13 worktree (find it with `git -C ~/dev/utils/docket worktree list`) and its report under ~/dev/utils/docket/builds/docket-4bo.13/, to match what the window sends and parses. If it disagrees with the ticket, stop and ask the coordinator.
- README.md "Find a build"


## Tickets
sk-wrx. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of coordinator-start with its existing fakes for `hc`, `herdr-app` and `claude`.
- `verify-before-claiming` for the one real headless run.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against ab98463aa7324bfadedcc13184f771df1303765c: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Forms: `coordinator-start --headless --json [--fresh | --resume-from <ended address>] REPO` and the same with `--global` in place of REPO. `--headless` requires `--json`; `--focus`/`--expect` cannot be combined with `--headless` (exit 2).
- Headless makes no `herdr-app` call at all, on start, reuse or resume. The terminal is a persistent labelled `hc` terminal with the same labels, name, working folder, prompt and session id handling as today's forms.
- Default: reuse the live coordinator for that checkout (or the live global one) if there is one, else resume a hung-up one exactly as today's default does, else start.
- `--fresh`: as today, skip recovery when none is live; still reuse a live one.
- `--resume-from <ended address>`: that address must be the ended (hung-up) coordinator for this checkout or the ended global coordinator; resume it. If a coordinator is already live, or the address is not that ended coordinator, or it cannot be resumed, fail; never start fresh instead.
- Success: exit 0 and stdout is exactly one line `{"address":"<address>"}` for a terminal verified live with the expected role label and working folder. Nothing else on stdout. Failure: nonzero, a plain message on stderr, empty stdout.
- Existing interactive forms and their output are unchanged.
- The window calls it as `~/.claude/skills/dispatch/scripts/coordinator-start`; no machine-specific paths in code or docs.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and test_coordinator_start.py; README.md (one line under "Find a build"); skills/dispatch/recovery.md or global.md only if a sentence must name the new form.
- Never start, focus, message or stop a real coordinator for a real repo, and never touch the live coordinators (t75, t1dx, t1fx, t16s) or the parked ones (t1cb, t1bn, t8r). The real run uses a scratch git checkout under your scratch folder; kill the terminal you started and list its address in the report.
- Sibling build in this repo now: skills-coverwarn (sk-ovh: global.md and orient text). Stay out of the covered branch of global.md.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-wrx devserve up`; otherwise use the launch owner skills-headless. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-wrx/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: headless start prints only the JSON line and makes no herdr-app call; reuse of a live one likewise; `--fresh`; `--resume-from` with the right ended address resumes; with a wrong address, with a live coordinator, or when resume fails it exits nonzero with empty stdout and starts nothing; `--global` variants; `--headless` without `--json` and with `--focus` exit 2; existing forms unchanged.
- One real run in a scratch checkout: headless start returns an address; `hc get` shows it live with the role label and that folder; a second call returns the same address; no app space was focused or created by the launcher.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
