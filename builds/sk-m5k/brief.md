# Brief: sk-m5k

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/m5k-self-brief on fix/sk-m5k-self-brief. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-m5k`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-m5k --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-m5k question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-m5k/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-m5k/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-m5k images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-m5k/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-m5k report] ~/dev/utils/skills/builds/sk-m5k/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`launch.py brief <ticket>` then `start` hands a coordinator's `--self` build to a Pi or agy build under the current docket. That includes a self loop that already holds a brief and report from an earlier build, and it never needs `loop.md` edited by hand.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-m5k` in the main checkout (both causes are described there).
- `skills/dispatch/scripts/launch.py`: `LIFECYCLE` (around line 819), `prepared()` (around line 955), `adopt()` (around line 1104), and how `start` runs after adopt.
- `skills/dispatch/scripts/loop_record.py` `read_record()`: the docket path (`state` from `docket doc show loop`) and the legacy parse.
- `docket doc show loop <id> --json` on any loop in this repo, to see docket's state names. The real case is read-only at `~/dev/utils/docket/builds/docket-6wr/` (loop.md, brief.md, report.md).
- `skills/dispatch/scripts/test_launch.py`: the adopt/brief tests and the fake docket.
- `skills/dispatch/launch.md`: the `--self` hand-off sentence.


## Tickets
sk-m5k. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the `launch.py brief`/`start` CLI with the fake docket and fake `hc`. Write these first:
- The fake docket reports `state: "coordinator"` for an `Author: coordinator` loop. `brief` writes the brief, and `start` launches in the existing worktree.
- The same self loop with `brief.md` and `report.md` already present from an earlier build follows your chosen path (below), and `start` then works.
- Legacy parse (no `state`) still works as before.
- Non-self builds are unchanged.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 9bec2067974f1f1dffed0a1811a997582663e5af: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Fix it in skills. docket's `coordinator` state stays.
- For old documents, pick one and say why in the report: either `adopt` keeps them as the previous round's documents and writes the next brief, or it refuses with an exact recovery command. Never tell anyone to edit `loop.md` by hand.
- Check the other `LIFECYCLE` events against docket's state names. Fix only real mismatches you can show with a test, and list them.


## Scope and boundaries
Allowed: `launch.py`, `loop_record.py` if needed, their tests, `launch.md`'s self hand-off text.

Off limits:
- `closeout.md`, `recovery.md`: sk-3yv is building there now (t2wm).
- `pi/house-guard/`: sk-em2 is building there now (t2wg).
- The docket repo and `~/dev/utils/docket/builds/` (read only).

`publish` merges main, so keep your edits inside these files.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-m5k devserve up`; otherwise use the launch owner m5k-self-brief. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-m5k/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-m5k --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/m5k-self-brief. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
