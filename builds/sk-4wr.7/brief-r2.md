# Brief: sk-4wr.7

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/closeoutrecords on feat/sk-4wr.7-closeout-scripts. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.7`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.7 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.7 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.7/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.7 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.7/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.7 report] ~/dev/utils/skills/builds/sk-4wr.7/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Round 2: a moved base must not cost the owner a fresh Approve when the pull request's head has not changed. Add a re-gate path and make pull requests published before this change mergeable.


## This round
Fix round 1 after coordinator review of commits 73d496e and ac22813. Two Important findings, both about `approved` refusing where the work is fine. The first comes from the round 1 brief itself, which asked for the refusal; this round replaces that decision.


## Read first
- ~/dev/utils/skills/builds/sk-4wr.7/report.md
- builds/sk-4wr.7/report.md (round 1); your `require_gates`, `gates`, `save_record` in closeout.py
- `~/dev/AGENTS.md` Workflow: an Approve covers one commit (the pull request head). Builds run in parallel here, so the base moves several times a day.


## Tickets
sk-4wr.7. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py command line with the existing fakes and scratch repos.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cf1a5554677fbb079008be4f261988574206150: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Finding 1 (Important, Spec): `require_gates` requires the gate record's base to equal the current base tip. Every other merge moves the base, so with four pull requests open each merge forces the other three through publish (new head) and a fresh owner Approve. The owner's approval is for the head; what must be re-proved after the base moves is that the merge result still passes, and that needs no new head.
  Fix: new subcommand `closeout.py regate <ticket> [--gate '<cmd>' …]`. In a temporary detached worktree it merges the current base tip into the pull request head (no commit pushed, nothing written to the build branch), and runs the gate commands there: those recorded in gates.json, or the `--gate` list when given. On success it rewrites gates.json with the unchanged tip, the new base, and the tree id of the trial merge. A merge conflict or a failed gate refuses and says to publish again (failed gates keep their log as publish does). The temporary worktree is always removed, with `git worktree remove` and never by force on a dirty tree other than the one it created.
  `approved` keeps requiring record.tip == pull request head == approved head, and record.base == current base tip; when only the base differs its refusal says: run `closeout.py regate <ticket>`.
- Finding 2 (Important, Standards: do not break what works): pull requests published before this change have no gates.json, here and in the other repos that use these scripts, so `approved` would refuse every one of them the day this merges. `regate <ticket> --gate …` with no existing record creates it for the current head and base, by the same trial merge. The missing-record refusal names that command.
- The publish path is unchanged from round 1 except what the shared helper needs.
- Siblings: sk-4wr.4 (pull request 119, open) changed `owner_ask` and added `import ask`; expect it on main before you are published. Stay out of `owner_ask`.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py, test_closeout.py, skills/dispatch/closeout.md (the step 6 sentence about a changed base).
- Tests use fakes or scratch repos only. Push nothing, merge nothing.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.7 devserve up`; otherwise use the launch owner closeoutrecords. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.7/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: base moved, head unchanged → `approved` refuses naming `regate`; `regate` passes → `approved` prints the pinned command for the same head; `regate` with a conflicting base refuses and leaves no worktree; `regate` with a failing gate refuses, keeps the log and leaves the old record untouched or removed (say which and why); no record plus `regate --gate …` creates one; head moved still requires publish.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
