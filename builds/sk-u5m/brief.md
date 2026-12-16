# Brief: sk-u5m

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-nodiff on fix/sk-u5m-held-report-nodiff-retire. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-u5m --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-u5m question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-u5m/report.md, not inside this worktree. Then run `hc send t75 "[sk-u5m report] /home/rpmessner/dev/utils/skills/builds/sk-u5m/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build that reports with no code change can be closed out cleanly: the wake-up check stops calling its report "unreported" once the ticket waits on the owner or another ticket, and `closeout.py retire` can retire it without a pull request.


## Read first
- AGENTS.md; `docket show sk-u5m` in the main checkout (the sk-oa3 incident)
- skills/dispatch/scripts/go-state.py (`unreported`, `stale_holds`) and test_go_state.py
- skills/dispatch/scripts/closeout.py (`check_retire`, `verify_merged`, the retire plan, `owner_ask`, the `--keep` forms merged today) and test_closeout.py
- skills/dispatch/closeout.md step 8
- The live case, read only: ticket sk-oa3, branch fix/sk-oa3-plugin-dialog in ../skills-plugindialog (no commits beyond its base), terminal t1n3, `docket hold --list --json`


## Tickets
sk-u5m. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of go-state.py and closeout.py with their existing fake docket and scratch git repos.
- No fresh-session test: this is script behaviour; closeout.md gets at most one clause.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 70a7b251f567cfd4b892d930dae316c62c4aa8d5: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- go-state.py `unreported` skips a ticket that has a hold whose `waits_on` is `owner` or a ticket that is not closed. A hold with no wait target, or on a closed ticket, does not hide it. Everything else about `unreported` is unchanged.
- closeout.py retire: when the build's branch has no commits beyond its recorded base SHA and the worktree is clean (untracked `.pi/` aside, as today), retire skips the merged-pull-request checks (`check_retire`'s pull request read and `verify_merged`) and runs the rest: ticket (`--close` or `--keep` with its form), previews, terminals, worktree, branch. Print one line saying it retired a build with no changes. A branch with commits and no merged pull request is still refused, as today.
- `--approved-in-chat` and the approval checks are untouched for branches with commits.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py, closeout.py and their tests; skills/dispatch/closeout.md step 8 (one clause).
- Do not retire, hold or edit sk-oa3 or touch t1n3 or ../skills-plugindialog; the coordinator does the real retire after merge. Use fakes and scratch repos.
- Sibling builds in this repo now: skills-epicdone (sk-v52, round 2: adds `finished_epics` to go-state.py and a retire line in closeout.py's `ticket`) and skills-slots (sk-iby: pickup table and launch.py). Keep your diff inside `unreported`, `check_retire`/`verify_merged` and the plan, without reordering other code.
- Run heavy commands under `nice -n 19`, one at a time; focused tests while working, the full suite once at the end.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-u5m devserve up`; otherwise use the launch owner skills-nodiff. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-u5m/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: a reported ticket held on the owner is not listed; held on an open ticket is not listed; held with no target, or on a closed ticket, is still listed; retire of a no-commit branch with no pull request completes every remaining step with `--close` and with `--keep … --question`; a branch with a commit and no pull request is still refused; a dirty worktree is refused.
- Real run of this branch's go-state.py from the main checkout no longer lists sk-oa3 under `unreported`.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
