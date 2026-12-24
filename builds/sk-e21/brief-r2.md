# Brief: sk-e21

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/scopedcoord on feat/sk-e21-scoped-coordinators. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-e21`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-e21 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-e21 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-e21/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-e21 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-e21/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-e21 report] ~/dev/utils/skills/builds/sk-e21/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
With one coordinator per initiative, each coordinator's launch, queue and turn-end reads cover only its own initiative, and orient shows which coordinator covers what. A coordinator with no scope behaves exactly as today.


## This round
Merge main (8945fac) into this branch and resolve the conflicts; your code review passed otherwise. Main gained sk-ap4 (pull request 143): `launch.py restart <ticket> [--model]` and a provider check, both in `start()` and `prepare()`; `loop_record.apply_restarts` resolves `Restart model` and `Restart terminal`. Conflicts are in launch.py `start()` (signature, the scope check vs the provider check after the HEAD check, the `hc run` command's `--model` vs your scope label, and the registration block: your ExitStack registration vs main's `with instruct.checkout_lock()` that now also writes the `Restart`/`Restart terminal` lines) and in test_launch.py.

- Keep both behaviours: restart and scope checks both run under your registration lock; a restart of a scoped build keeps the `scope=<epic>` label and the `Coordinator scope` check; the launch uses `selected` (restart model) as the model.
- Add one test: restarting a scoped build relaunches with both `ticket=` and `scope=` labels and the restart model.
- Commit the merge on this branch (a normal merge commit, no rebase).


## Read first
- AGENTS.md; `docket show sk-e21` (body and notes)
- The spec, read only, in the docket repo: ~/dev/utils/docket/docs/specs/epic-coordinators.md, decisions 1, 2, 9, 11, 12, 14, 16 and 21, and the "Initiative coordinator lifecycle" section
- `docket ready --help`, `docket stalled --help` (installed: `--scope EPIC|repo`, merged as docket-8i6.1)
- skills/dispatch/scripts/go-state.py, launch.py (prepare, start, go, capacity and pickup checks, the `hc run` labels), coordinator-start (how roles and labels are set); skills/orient/SKILL.md; their tests
- `hc get <your own address> --json` for the label shape


## Tickets
sk-e21. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the go-state.py and launch.py command lines with the existing fakes. Make the fakes' `--scope` replies match what the real docket returns: probe real docket in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME (two top-level epics with approved children if the approval can be made there; if the guard refuses approving in a scratch repo, as it did for sk-aol, do not work around it: use `--scope` on unapproved tickets without `--go` and say so).
- `writing-for-agents` for the orient change: reference text, one lookup check of five.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 1d7e40d8faa7ea9680163ce7c00b5f555e2f613b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Scope comes from the session's own Herdr labels: `scope=<top-level epic id>` with `role=coordinator`. Read it once from `hc get "$HC_TERMINAL_ID" --json`. No `scope` label: repo coordinator, pass `--scope repo` only if the repo actually has a live scoped coordinator, otherwise call docket exactly as today (unscoped output is byte-identical per docket). A scope value that is not letters, digits, `.` or `-`: exit 1 (unknown), as dotfiles treats it.
- go-state.py: pass the scope to `docket ready --go --json` and `docket stalled --json`, so a coordinator is held only to its own queue (decision 12). The emitted keys are unchanged.
- launch.py: a scoped coordinator's launch labels the build `scope=<epic>` as well as `ticket=<id>`; it refuses a build whose tickets (primary and `--also`) are not all under that top-level epic (decision 21), naming the stray ticket. A repo coordinator's launch refuses tickets under an initiative with a live scoped coordinator, and is unchanged otherwise. Capacity, pickup and scope are rechecked at start, just before `hc run` (registration), under the existing lock.
- orient: in Live state, report each repo's coordinators by scope (repo, or the epic id and title), and an initiative with approved work but no live coordinator as covered by the repo coordinator (decision 16). Fewest words.
- Turn-end checks (stalled-go.py, recorded-asks.py) are dotfiles' dot-zng; do not edit ~/.claude/hooks. They read go-state.py's output; make sure scoped output is what they need and say in the report what dot-zng should read.
- Guards: dotfiles dot-98a is live: a scoped coordinator is refused `gh pr merge` and otherwise keeps coordinator commands. Do not start a real scoped coordinator; tests use fakes and scratch repos only.
- Not skills/dispatch/SKILL.md (about 8,960 of 9,000 bytes); put any coordinator-facing line in launch.md or go-queue.md.
- Running sibling: sk-r1n is published as a pull request; its build is finished. No conflict expected (closeout.py and sync-main.py are not in this scope).


## Scope and boundaries
- Allowed: go-state.py, launch.py, coordinator-start only if the scope label must be set at start (say so first in the report if so), their tests, skills/orient/SKILL.md, skills/dispatch/launch.md or go-queue.md.
- Create no docket records in the real repo. Start no coordinator.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-e21 devserve up`; otherwise use the launch owner scopedcoord. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-e21/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- No conflict markers; `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass; the new test passes.
- Report what you changed in the resolution, briefly.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
