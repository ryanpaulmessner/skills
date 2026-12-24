# Brief: sk-xt9

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/xt9-loop-switch on chore/sk-xt9-loop-switch. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xt9`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xt9 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xt9 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-xt9/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xt9 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xt9/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-xt9 report] ~/dev/utils/skills/builds/sk-xt9/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator records a mid-build model switch, a coordinator change after restart, and a recovery note in a build's `loop.md` with one command, never by hand. The record always stays valid for `docket doc show loop <ticket>`, and `loop_record.read` returns the current model and coordinator.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xt9` in the main checkout.
- `skills/dispatch/scripts/loop_record.py`: `apply_restarts` already handles append-only `- Restart model:` lines because docket rejects duplicate `Model`, `Launch` and `Terminal` fields.
- Running sibling sk-vce (worktree `~/dev/utils/vce-model-fallback`, branch `feat/sk-vce-model-fallback`, read only) extends that regex to `- (Restart|Fallback) model:` and writes `Fallback model:` lines for automatic usage-limit fallback. Read its diff against e53e604.
- `skills/dispatch/scripts/launch.py`: how `restart` and `round` append lines and lock the record.
- docket's loop validation: `docket doc show loop --help`, plus the docket repo `~/dev/utils/docket` (read only; find the loop document parser with `rg -n "fix_rounds|Restart model" crates`) to learn which fields may repeat and how unknown lines are kept.
- `skills/dispatch/models.md` (Pinning, "Keep the error and model in the loop record") and `skills/dispatch/recovery.md` ("Update the loop record").
- The incident: on 2026-12-17 the coordinator appended a second `- Coordinator:` and `- Model:` line to sk-hsb, sk-vce and sk-stz loop records. Docket rejected them and `closeout.py gate` failed for sk-hsb.


## Tickets
sk-xt9. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the CLI seam of the new subcommand, with tests that write a real loop.md in a temp dir and run `loop_record.read` on it (fake `docket doc show` as the existing tests do). Cases: model switch twice → `read` returns the latest model, no duplicate `Model:`; coordinator change → `read` returns the new coordinator, no duplicate `Coordinator:`; recovery note appended; a record with sk-vce-style `Fallback model:` lines still reads correctly in combination. Use `writing-for-agents` for the doc edits.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e53e604759d56eb01a230d13b9f380a1fed5c008: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Append-only, the same way `Restart model:` already works: never rewrite or delete existing lines. Add repeatable lines (for example `- Switch model: <provider/model>`, `- Switch coordinator: <address>`, `- Recovery: <text>`) and teach `loop_record` to apply the latest. Choose names consistent with sk-vce's `Fallback model:` and fold that into the same regex/helper so either order of merge works.
- Use the existing record lock that launch.py uses for loop writes.
- Model values must be `provider/model` that `pi --list-models` lists, the same check launch uses. Coordinator values must be a live `hc` address.


## Scope and boundaries
Allowed: `skills/dispatch/scripts/loop_record.py`, a subcommand in `launch.py` or a small new script next to it, their tests, and the loop-record lines in `skills/dispatch/models.md` and `skills/dispatch/recovery.md`. Off limits: the docket repo, sk-vce's worktree, real `builds/*/loop.md` files (use temp copies). Running siblings: sk-vce (loop_record.py regex, models.md), sk-hsb (launch.py model default), sk-aie (models.md default), sk-stz (coordinator-start), sk-aic (ask.py). Keep edits small to merge with them.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xt9 devserve up`; otherwise use the launch owner xt9-loop-switch. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xt9/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and the docs name the command where they now say "update the loop record".
- Gates:
  - `python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
  - `python3 scripts/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xt9 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xt9-loop-switch. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
