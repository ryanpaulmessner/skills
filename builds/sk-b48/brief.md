# Brief: sk-b48

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/scratchsweep on feat/sk-b48-retire-scratch-sessions. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-b48`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-b48 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-b48 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-b48/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-b48 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-b48/report.md, not inside this worktree. Then run `hc send t75 "[sk-b48 report] ~/dev/utils/skills/builds/sk-b48/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
After a build that started scratch sessions, retire removes the finished ones itself, so the coordinator no longer removes them address by address.


## Read first
- AGENTS.md; `docket show sk-b48`
- skills/dispatch/scripts/closeout.py: `terminals`, `remove_terminals`, `check_retire` and how retire decides which terminals belong to the build (it matches the loop record's address, labels, worktree and branch); test_closeout.py's fake `hc`
- `hc --skill` and `hc ls --help`, `hc get --help`: how labels are filtered and read. `hc ls --json` does not print labels; `--label` filters, and `hc get <address> --json` shows them.
- skills/dispatch/brief-template.md: the line telling builds to label scratch sessions `scratch=1` and `ticket=<id>`


## Tickets
sk-b48. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py command line with the existing fake `hc`; extend the fake only as far as the real `hc` behaves. Establish from the real `hc ls --all --label scratch=1 --label ticket=<some id> --json` (read only; an id with no terminals is fine) whether two `--label` flags mean both, and what a finished terminal's `state` reads.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against dba5f5c150510147ceeaacbdd2ab4a3945dccf22: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Find out first why today's scratch sessions survived retire: `terminals(a)` may already see every terminal labelled `ticket=<id>` and refuse or skip the extra ones, or may look only at the build's own address. Say which in the report; the fix follows from it.
- Retire removes a terminal only if all hold: labelled `scratch=1`; labelled `ticket=<id>` for a ticket this retire covers; state finished (not live); and it is not the build terminal. It runs after the build terminal itself is removed, as its own step in the retire plan, and prints each address removed.
- A live terminal with those labels is never killed: retire names it in its output and continues. It does not fail the retire.
- Anything without the `scratch=1` label, or with another ticket's label, is untouched. Never match by name.
- If the listing cannot be read, the step reports that and retire continues; scratch cleanup must not block closing a merged ticket.
- No change to how the build terminal itself is verified and removed.
- No siblings are running.


## Scope and boundaries
- Allowed: closeout.py and test_closeout.py; one clause in closeout.md's terminal removal step if it tells the coordinator to remove scratch sessions by hand.
- Start, kill or remove no real terminal other than scratch sessions you start yourself for a probe (labelled `scratch=1` and `ticket=sk-b48`); leave those for this ticket's own retire to remove, as the first real use.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-b48 devserve up`; otherwise use the launch owner scratchsweep. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-b48/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: two finished terminals labelled `scratch=1` and `ticket=x-1` are removed; a live one with the same labels is named and kept and retire still succeeds; a finished terminal labelled only `ticket=x-2`, and one labelled `scratch=1` with another ticket, are untouched; an unreadable listing is reported and retire completes.
- Leave two finished scratch sessions labelled `scratch=1` and `ticket=sk-b48` behind and list their addresses in the report.
- Gates for the touched paths: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.
- Small: write the report in the `pr` skill's shape (Summary, Evidence, Merge Danger) followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
