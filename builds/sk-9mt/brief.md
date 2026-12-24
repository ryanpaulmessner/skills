# Brief: sk-9mt

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/restart-attempts on fix/sk-9mt-restart-attempts. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-9mt`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-9mt --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-9mt question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-9mt/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-9mt/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-9mt images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-9mt/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-9mt report] ~/dev/utils/skills/builds/sk-9mt/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Restarting a build after two failed attempts works without a manual `hc rm`, and retiring a build removes every finished terminal it left behind.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-9mt` in the main checkout (the dot-vu4 sequence: t2rk failed, restart made t2rp, which failed, and the next restart refused with `name in use` until `hc rm t2rk`; retire left t2rp behind).
- `skills/dispatch/scripts/launch.py` `available()` (~line 204): a finished row is skipped only when it is `previous`. Read its callers (`start`, `restart`, `round`, `resume`) and `ticket_terminals()`.
- `skills/dispatch/scripts/closeout.py` retire: `remove_terminals()` and `terminals(a)`, and how scratch sessions are found.
- `hc --skill` (`hc ls --all`, `hc rm`).


## Tickets
sk-9mt. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through `test_launch.py` and `test_closeout.py` with fake `hc`:
- With finished t1 (an earlier attempt: same name, same worktree as cwd, `ticket=` label) and finished t2 (recorded in loop.md), `restart` starts a new terminal without `name in use`.
- A finished or live terminal with the same name but a different cwd or ticket label still refuses.
- `retire` removes t1, t2 and the latest terminal, and leaves unrelated terminals alone.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 16d8a74aa2f3d92f2095fe7b4a7c81a0a2ce08ae: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- An earlier attempt is recognized by its name, worktree cwd and `ticket=` label together. Never by name alone.
- In `available()`, treat matching finished attempts like `previous`: skip them, and remove them with `hc rm` if a name collision would otherwise block the new terminal. Never touch live terminals.


## Scope and boundaries
Allowed: `launch.py` `available()` (and a small helper), `closeout.py` retire terminal discovery, and their tests. Off limits: docket, `~/.claude/hooks/`, real `builds/*`, live terminals. Siblings running:
- sk-vat: `launch.py` `default_model`, `launch_model`, startup limit marking, `model_fallback.py`.
- sk-j54: `ask.py`, `closeout.py` publish resume and gate reuse.
- sk-flt: `go-state.py`, `model_fallback.choose`, docs.
- sk-8uy: `tight-spec` and `to-tickets`.
- sk-z5v: new `recheck.py`, in review.

Keep `closeout.py` edits to retire.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-9mt devserve up`; otherwise use the launch owner restart-attempts. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-9mt/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-9mt --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/restart-attempts. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
