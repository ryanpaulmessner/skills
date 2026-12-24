# Brief: sk-rsv

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/narrowrecords on fix/sk-rsv-publish-scope. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-rsv`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-rsv --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-rsv question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-rsv/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-rsv images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-rsv/report.md, not inside this worktree. Then run `hc send t75 "[sk-rsv report] ~/dev/utils/skills/builds/sk-rsv/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Publish carries only what belongs to the change it publishes, never stops because of another ticket's files, and the records command can show and limit what it would commit.


## Read first
- AGENTS.md; `docket show sk-rsv` (the body and the note are the spec)
- skills/dispatch/scripts/closeout.py: `build_records`, `documents`, `commit_files`, `check_records`, `records_commit`, `ticket` (retire's close step), `push`; sync-main.py: `local_records`, `managed`, `scrub`; their tests
- skills/dispatch/closeout.md step 9


## Tickets
sk-rsv. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py command line with the existing scratch repositories and local bare remotes. Reproduce the reported failure first: a publish for ticket A with an untracked symlink under `builds/B/` fails with "unsafe record path".

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 69dab4c9abbd49be78461e995ac2cb3b6bb51f0c: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
Three fixes, one commit each, in this order.

1. **Closed tickets ride from a pending list, not a scan.** `retire --close` appends each ticket id it closes to a pending list under the git common dir (one id per line; choose the file name beside the existing `dispatch-*.lock` files). The next `publish` in that checkout carries exactly the listed ticket files that still differ from the base, prints `Carrying closed ticket: <id>` for each, and removes an id from the list only after its push succeeds. A listed ticket whose file no longer differs is dropped from the list silently. `build_records` no longer calls `local_records`, so nothing outside the published tickets' own `tickets/<id>.md` and `builds/<id>/` and the listed ticket files is even looked at. An unsafe path is refused only when it is one of the files this publish would commit. Take the list under the same lock retire and publish already share, or a lock of its own if they share none; two publishes must not both carry and clear the same id.
2. **`records --list`** prints every path it would commit, one per line, with a count per folder, and commits, pushes and creates nothing. **`records --folder <name>`** (repeatable: tickets, questions, steps, builds) limits what it takes; without it, behaviour is as today. The generated body's counts reflect what was taken.
3. **`records` scrubs** the home folder to `~` in committed copies exactly as publish does (same function), and sync after its merge drops the local copies.

- Tickets closed before this change and still differing from main (there are some in this checkout and 85 in docket's) are not carried by publish any more; they go out with `records --folder tickets` after the coordinator has read the `--list` output. Say so in closeout.md step 9 in one sentence.
- No siblings are running.


## Scope and boundaries
- Allowed: closeout.py, sync-main.py, their tests, closeout.md step 9. Not skills/dispatch/SKILL.md (about 8,960 of 9,000 bytes).
- Never push or touch a real pull request. Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-rsv devserve up`; otherwise use the launch owner narrowrecords. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-rsv/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: the reproduced symlink case now publishes and commits nothing from the other ticket's folder; a symlink in the published ticket's own folder is still refused; a closed ticket not on the pending list does not ride; a retired one does, once, and is cleared after push and kept after a failed push; `records --list` changes nothing on disk or remote; `--folder tickets` commits only ticket files; records commits `~` for the home folder.
- Gates for the touched paths: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.
- Small: write the report in the `pr` skill's shape (Summary, Evidence, Merge Danger) followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
