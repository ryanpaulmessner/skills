# Brief: sk-ser

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/emptymerge on fix/sk-ser-retire-empty-merge. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-ser`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-ser --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-ser question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-ser/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-ser images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-ser/report.md, not inside this worktree. Then run `hc send t75 "[sk-ser report] ~/dev/utils/skills/builds/sk-ser/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Retiring a merged build no longer stops because its worktree has an extra local merge commit that adds nothing, and publish tells the build that later commits are not in the pull request.


## Read first
- AGENTS.md; `docket show sk-ser` (body and note: the docket coordinator's case and the four-step hand recovery that worked)
- skills/dispatch/scripts/closeout.py: `check_retire`, `verify_merged`, `merged_pull`, `sync_main`, the publish step that prints the pull request URL; test_closeout.py's scratch repositories with local bare remotes
- skills/dispatch/closeout.md step 8 (retire)


## Tickets
sk-ser. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py command line. Reproduce first in a scratch repo: publish, merge the pull request (the fakes' way), move the base on, then make a local merge of the new base into the build branch; retire fails at verify_merged.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 4ec5b6ca62d0305541caf038ec5976da68e8c831: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- `verify_merged` accepts a local tip that the base does not contain when every commit between the published head (the pull request's merged head) and the local tip is a merge commit whose other parents are all in the base, and whose tree equals the tree of the base tip or of the base commit that merged the pull request. It prints each accepted commit, one line each. Any other commit, a non-merge, or a merge with new content: refuse exactly as today.
- The published head comes from the merged pull request (`headRefOid`), not from the local branch.
- A detached worktree stays refused; no change there.
- After a successful push, publish prints one line: "Commits made in <worktree> after this point are not in the pull request."
- closeout.md step 8: one sentence for the case retire still refuses (a real local commit): stop and inspect, do not move the branch.
- Not skills/dispatch/SKILL.md (about 8,960 of 9,000 bytes).
- Running sibling: sk-mdw (`pairfocus`) edits coordinator-start and possibly chat.md or launch.md. Stay out of those.


## Scope and boundaries
- Allowed: closeout.py, test_closeout.py, closeout.md step 8.
- Never push or touch a real pull request. Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-ser devserve up`; otherwise use the launch owner emptymerge. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-ser/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: the reproduced case retires and names the merge; two such merges in a row retire; a local commit that changes a file is refused as today; a merge that brings in a commit not in the base is refused; publish prints the new line.
- Gates for the touched paths: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.
- Small: write the report in the `pr` skill's shape (Summary, Evidence, Merge Danger) followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
