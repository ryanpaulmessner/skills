# Brief: sk-0zu

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/design-pack-path on fix/sk-0zu-design-pack-path. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-0zu`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-0zu --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-0zu question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-0zu/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-0zu images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-0zu/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-0zu report] ~/dev/utils/skills/builds/sk-0zu/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A design round's `design-pack` views land in `builds/<ticket>/evidence/`, where `closeout.py publish` accepts them, so the real build's publish no longer fails at the documents step.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-0zu` in the main checkout.
- `skills/dispatch/brief-template.md` line 16 (the design-round Standing rule: "produce only `design-pack` views under {repo}/builds/{ticket}/").
- `skills/dispatch/scripts/closeout.py`: the documents step that refuses `not a document layout path`, and the `evidence/` folder handling (~line 263).
- `skills/design-pack/SKILL.md` and `skills/dispatch/closeout.md` step 3, for any mention of where the pack goes.
- `skills/dispatch/scripts/test_launch.py` (design-round brief tests, e.g. the `--design round` cases) and `test_closeout.py` (~line 1226, the layout-path refusal).


## Tickets
sk-0zu. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at two seams: `test_launch.py` (a prepared design-round brief names `builds/<ticket>/evidence/` for the views) and `test_closeout.py` (publish carries `builds/<ticket>/evidence/design-pack.md`; a stray `builds/<ticket>/design-pack.md` is refused with a message naming `evidence/`). Use `writing-for-agents` for the template sentence. No live Pi test sessions: Pi models are limited today. Verify the wording by inspection.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Location: `{repo}/builds/{ticket}/evidence/design-pack.md`. Do not add a docket document kind.
- Keep the `.pi/design/` PNGs and `pr-assets` flow unchanged.


## Scope and boundaries
Allowed: `skills/dispatch/brief-template.md` (that rule), `skills/dispatch/scripts/closeout.py` (refusal message only), `skills/design-pack/SKILL.md` and `skills/dispatch/closeout.md` only where they name the location, and the two test files. Off limits: real `builds/*`, docket source. Siblings running: sk-p8u (`launch.py`, `launch.md`, `recovery.md`, `models.md`) and sk-81o (`chat.md`, `tickets`, `to-tickets`, `tight-spec`, `ask.py`). Keep clear of their files.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-0zu devserve up`; otherwise use the launch owner design-pack-path. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-0zu/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0zu --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/design-pack-path. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
