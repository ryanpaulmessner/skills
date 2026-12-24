# Brief: sk-stz

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/stz-bare-shell on fix/sk-stz-bare-shell. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-stz`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-stz --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-stz question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-stz/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-stz images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-stz/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-stz report] ~/dev/utils/skills/builds/sk-stz/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
After a Herdr restart, a coordinator terminal restored as a plain shell (live, `role=coordinator` label kept, no agent in the foreground) no longer blocks `coordinator-start`. Instead of printing "already running at tX" and focusing the shell tab, `coordinator-start` treats that terminal as stale: it drops its `role` label and recovers in a new terminal, resuming the stale terminal's `session` label exactly as the hang-up recovery path already does. A live terminal with an agent in the foreground is still reported as running, unchanged.


## Read first
- `~/dev/utils/skills/CLAUDE.md` (repo rules, Python 3.9+ minimum).
- `tickets/sk-stz.md` in the main checkout (`docket show sk-stz`).
- `skills/dispatch/scripts/coordinator-start`: `existing()` (line ~128), `resume_id()` and `recovery()` (~229-290), `main` callers of `existing()` (~449-510, including `--pair` and `--expect`).
- `skills/dispatch/scripts/test_coordinator_start.py` for how `hc` is faked.
- `skills/dispatch/recovery.md` → Coordinator ended.
- Reachability reference: docket-core `coordinator.rs` in `~/dev/utils/docket` treats a terminal as reachable only when `t.agent().is_ok()`. Read it (read-only) to match the meaning of "agent in the foreground" with `hc get --json` fields (`agent`, `status`, `foreground`). Probe the real shape with `hc get t2fx --json` (a live owner-chat restored as bare zsh) and `hc get t2j7 --json` (a live Claude coordinator); read only.


## Tickets
sk-stz. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the `coordinator-start` CLI seam through the existing fake-`hc` harness in `test_coordinator_start.py`: first a failing test where `hc ls` shows a live `role=coordinator` terminal for the repo whose `hc get` shows a bare shell with a `session` label; expect the role label removed and a new coordinator started with that session resumed (no "already running"). Keep a test that a live agent coordinator still returns "already running". Also cover: bare shell without a valid session label starts fresh; `--pair` path.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e53e604759d56eb01a230d13b9f380a1fed5c008: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Stale = live `role=coordinator` terminal whose foreground is not an agent, matching docket-core's `agent().is_ok()` meaning.
- Recover by removing the stale terminal's `role` label (leave the terminal itself running; never kill it) and starting a new terminal that resumes its `session` label, reusing the existing resume code rather than a new path.
- Scope is the coordinator role. If you find owner-chat (`--pair`) has the same failure (t2fx is a bare-zsh `role=owner-chat` now), report it as discovered work; do not change owner-chat behaviour in this build.


## Scope and boundaries
Allowed: `skills/dispatch/scripts/coordinator-start`, `skills/dispatch/scripts/test_coordinator_start.py`, and a line in `skills/dispatch/recovery.md` if the behaviour description needs it. Off limits: docket repo, herdr-core, other dispatch scripts. Do not run `coordinator-start` against the real repo or touch real terminals' labels; all probes use the test fakes or read-only `hc get`. Sibling builds possibly touching dispatch scripts: sk-aie (model default, brief-template.md/models.md). Stalled, not running: sk-hsb and sk-vce (launch.py).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-stz devserve up`; otherwise use the launch owner stz-bare-shell. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-stz/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The failing-first tests above pass, plus the full suite:
  - `python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
  - `python3 scripts/check.py`
- Report shows the `hc get --json` fields you matched for "agent in foreground", with the probe output from t2fx and t2j7.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-stz --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/stz-bare-shell. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
