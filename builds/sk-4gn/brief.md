# Brief: sk-4gn

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-keepask on fix/sk-4gn-keep-needs-ask. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4gn --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4gn question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-4gn/report.md, not inside this worktree. Then run `hc send t75 "[sk-4gn report] /home/rpmessner/dev/utils/skills/builds/sk-4gn/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Close-out can no longer leave approved work parked under a prose reason: `closeout.py retire --keep` always produces the owner's step or question (and holds on the owner) or holds on a named open ticket.


## Read first
- AGENTS.md; `docket show sk-4gn` in the main checkout (incident and build list)
- skills/dispatch/scripts/closeout.py (`retire`, `--keep`) and test_closeout.py (its fake docket)
- skills/dispatch/closeout.md (step 8 "Retire after merge" and the Try it text)
- `docket step create --help`, `docket question new --help`, `docket hold --help` (read the real flags; do not guess them)
- skills/tickets/SKILL.md (holds, owner asks)


## Tickets
sk-4gn. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of closeout.py with the existing fake docket in test_closeout.py.
- No fresh-session test needed: the script's refusal is the check, the closeout.md text only names the forms.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 88af1fb7966c221837c4541ff8b7aa72f90d1299: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- `retire <ticket> --keep '<reason>'` needs exactly one of:
  - `--step '<what the owner should try and what they should see>' [--copy '<command>'] [--then '<resume instruction>']`: creates the docket step for the ticket (default `--then`: read the result and close or continue the ticket), then holds with `--waits-on owner`, and prints the step id.
  - `--question '<text>' [--option '<label>' ...]`: creates a docket question for the ticket (kind `choice` when options are given, else `confirm`), holds with `--waits-on owner`, prints the question id. A question that references a pull request is refused by docket; pass that refusal through.
  - `--waits-on <ticket id>`: holds on that ticket; refused when the ticket is closed or unknown.
- A bare `--keep '<reason>'`, or more than one of the three, is refused (exit 2) before anything is created, with one line naming the three forms.
- If the record is created but the hold fails, exit nonzero and print the created id so nothing is filed twice on retry.
- `--close` is unchanged. Never pass `--owner` to docket; never answer a question or mark a step done.
- The coordinator does the one real `retire --keep --step` on this ticket at close-out; you do not.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py and test_closeout.py; skills/dispatch/closeout.md (a clause in step 8 and in the Try it text). Do not edit skills/dispatch/SKILL.md (it is at its byte cap and sibling builds edit it).
- Create no real steps, questions or holds in this repo; use the fake docket or a scratch repo.
- Sibling builds running now in this repo: skills-epicdone (sk-v52, also edits closeout.py `retire` output and closeout.md step 7) and skills-pickups (sk-06v, go-state.py, launch.py, SKILL.md). Keep your diff tight around `--keep` so the branches merge.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4gn devserve up`; otherwise use the launch owner skills-keepask. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4gn/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: each of the three forms creates the right record and hold with the right arguments; bare `--keep` refused with no docket call made; two forms together refused; `--waits-on` a closed ticket refused; hold failure after a created step prints the step id and exits nonzero.
- `closeout.py retire --help` shows the three forms.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, and `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
