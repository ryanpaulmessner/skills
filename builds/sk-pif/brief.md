# Brief: sk-pif

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/onerun on fix/sk-pif-one-run-design-publish. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-pif`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-pif --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-pif question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-pif/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-pif images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-pif/report.md, not inside this worktree. Then run `hc send t75 "[sk-pif report] /home/rpmessner/dev/utils/skills/builds/sk-pif/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`closeout.py publish` accepts a correct design pull request body in one run. Today the `Captured: <base> <head>` line is checked against HEAD, then publish itself moves HEAD (merging the base, committing the documents), and the push step refuses the same body.


## Read first
- AGENTS.md; `docket show sk-pif` in the main checkout
- skills/dispatch/scripts/closeout.py: the publish steps in order (check_publish, merge, documents, gates, push, pull_request), where `Captured:` is built and required, and how a resumed publish skips finished steps
- skills/dispatch/closeout.md step 6 and the `pr` skill's Evidence section (what Captured is for: proof the screenshots match the code)
- test_closeout.py, the design publication tests


## Tickets
sk-pif. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at `closeout.py publish` on scratch git repos, as the existing tests run it. Failing first: reproduce the two-run refusal before changing anything.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 77e3ec486f0461efccde83e93416ef52a3081d03: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Keep the guarantee: the captures were taken from the product code being published. Never loosen it to "any commit".
- Preferred shape: the Captured head names the build's last commit before publish adds anything, and publish accepts it when the only differences between that commit and the published HEAD are publish's own additions (the documents under builds/ and a base merge). Decide how to treat a base merge that changes product code: if the merge brings in files outside builds/, the captured code is no longer what ships, so either refuse with a sentence saying to recapture, or accept only when `git diff --quiet CAPTURED HEAD -- . ':(exclude)builds'` passes. Pick one, say why, and test both sides.
- Repos with a work branch (sk-h7n, merged): the base is the selected base from `branches()`, not always main. Do not reintroduce a default-branch assumption.
- The refusal text must tell the coordinator exactly which SHA to write.
- Update closeout.md or the pr skill only if the instruction for the Captured line changes; one line.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py, test_closeout.py, at most one line in skills/dispatch/closeout.md or skills/pr/SKILL.md.
- Siblings: sk-0va (worktree recordsagain) edits closeout.py's `records` path and its tests; open pull request 107 adds two lines at the top of closeout.py. Stay out of both areas.
- Run tests with `nice -n 19`.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-pif devserve up`; otherwise use the launch owner onerun. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-pif/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, each failing first: a design body whose Captured line names the build's last commit publishes in one run when the base has moved and documents are added; a Captured line naming a commit whose product code differs from what is published still refuses, with the SHA to use; non-design publishes unchanged.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` and the same under `nice -n 19 uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
