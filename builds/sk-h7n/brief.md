# Brief: sk-h7n

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-workbranch on feat/sk-h7n-work-branch. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-h7n`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-h7n --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-h7n question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-h7n/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-h7n images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-h7n/report.md, not inside this worktree. Then run `hc send t75 "[sk-h7n report] /home/rpmessner/dev/utils/skills/builds/sk-h7n/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
In a repo whose pull requests go into an integration ("work") branch rather than the default branch, the coordinator's tools (publish, the merge check, retire, sync, records, the design-round check and the launcher's branch refusals) use that work branch. A repo without the setting behaves exactly as today.


## Read first
- AGENTS.md; `docket show sk-h7n` in the main checkout: the body and all three notes (the facts about docket's layout and the exact read docket will ship)
- skills/dispatch/scripts/sync-main.py (`default_branch()` and everything that uses the main checkout's HEAD), closeout.py (every use of `a.base`, `a.target`, `'HEAD'`, `SYNC['default_branch']`; `check_round_history`; `records`), launch.py (`check_branch`, `check_tree`)
- their tests (real git with a bare origin): test_sync_main.py, test_closeout.py, test_launch.py
- skills/dispatch/closeout.md, launch.md (wording that says "main" or "default branch")


## Tickets
sk-h7n. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the three scripts' command lines with the existing harnesses and real git: a fixture repo whose origin has `main` (default) and `work`, with the fake `docket branch --json` answering.
- `codebase-design`: one function answers "what is this repo's base", used everywhere; no second copy of the rule.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against dd1403285e7e746f0142e9d4517c3e847152f2fa: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The source is docket, one read: `docket branch --json` run in the checkout prints `{"work_branch":"...","default_branch":"..."}`. `work_branch` equals the default branch when the repo sets none. It exits non-zero with a sentence when origin, the default branch or the named work branch is missing from the cached origin refs. It never fetches. This command is NOT installed yet (docket-9fj is building): build against a fake that prints exactly this, and treat "unknown command" (the installed docket's exit and message for an unknown subcommand: read it with `docket branch --json` yourself, read only) as "no setting: behave exactly as today". Any other failure of the read refuses the operation with docket's sentence. Validate the output strictly (both keys, non-empty strings, nothing else assumed).
- Because the read never fetches, publish, approved, retire and sync run `git fetch origin` first where they already depend on fresh refs, and refuse if `origin/<work branch>` does not exist after the fetch.
- "Base" everywhere becomes the work branch: publish merges `origin/<work>` into the build branch, opens the pull request with `--base <work>`, and the Captured line compares against it; the existing-pull-request check, `approved` ("PR targets a different base") and retire ("need a MERGED pull request for BRANCH into BASE") use it.
- Never compare against the main checkout's HEAD when the work branch differs from the default: docket's main checkout stays on main. Retire's "tip merged" check and the design-round protected-history check use `origin/<work>` (and for the design round, still also every other origin branch, as sk-il7 made it).
- sync-main: when work == default, exactly today's behaviour. When they differ: do not move or modify the main checkout; fetch origin; report the work branch's new SHA; and still do today's "drop identical local record copies" step only if it is correct against the work branch (work out what that step compares and say what you did; if it cannot be made correct in this ticket, refuse with a clear sentence rather than compare against the wrong branch).
- records: targets the work branch like code.
- launch: `check_branch` refuses the default branch AND the work branch as a build branch; a new worktree is created from `origin/<work>` when work != default (today: from the main checkout's HEAD), and the recorded Base SHA is that commit.
- Never push the default branch or the work branch from any command.
- Docs: closeout.md and launch.md say "the repo's base (docket branch: the work branch, else the default branch)" once, and stop saying "main" where the base is meant. SKILL.md only if a byte-neutral word swap is needed (cap 9,000 bytes).


## Scope and boundaries
- Allowed: skills/dispatch/scripts/sync-main.py, closeout.py, launch.py and their tests; closeout.md, launch.md; one line of SKILL.md at most.
- Sibling work now: skills-anotherround (sk-etu) is adding `launch.py round` and touching closeout.py's reading of Report/Brief, launch.md, closeout.md, recovery.md; open pull request 99 (sk-te6) changes closeout.py `check_captures` and test fixtures; open pull request 98 changes go-queue.md and one SKILL.md line. Expect to merge main more than once; keep your change to the base logic.
- Never touch ~/dev/utils/docket, its worktrees or config. Do not run docket write commands anywhere.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-h7n devserve up`; otherwise use the launch owner skills-workbranch. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-h7n/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first, real git, with a work branch that differs from the default: publish merges the work branch, opens the pull request against it and requires the Captured line against it; `approved` and `retire` accept a pull request into the work branch and refuse one into main; retire's merged check passes when the tip is in `origin/work` though the main checkout sits on main; the design-round check accepts a base on the work branch; launch refuses the work branch as a build branch and bases a new worktree on `origin/work`; sync leaves the main checkout alone; records targets the work branch.
- With `docket branch` unknown (today's docket) and with work == default: every existing test passes unchanged.
- The read failing for another reason, malformed output, or a work branch missing on origin after fetch: each refuses with a clear sentence and changes nothing.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 -m unittest discover -s scripts`, `python3 scripts/check.py` pass, and the dispatch suite passes under Python 3.9 (`uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`).
- The report has a heading "For docket" listing exactly what the skills expect from `docket branch --json` (keys, exit codes, the unknown-command fallback) so t1fx can check docket-9fj against it before shipping.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
