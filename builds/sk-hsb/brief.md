# Brief: sk-hsb

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/hsb-build-model on feat/sk-hsb-build-model. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-hsb`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-hsb --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-hsb question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-hsb/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-hsb images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-hsb/report.md, not inside this worktree. Then run `hc send t75 "[sk-hsb report] ~/dev/utils/skills/builds/sk-hsb/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
One place to change the model new Pi builds start on, set with one command that refuses a model Pi does not list, and a way to see the default plus each live build's model. Today the default is the first line of skills/dispatch/brief-template.md (`Default model: openai-codex/gpt-6.3-astra`).


## Read first
- AGENTS.md; `docket show sk-hsb`
- skills/dispatch/brief-template.md (first line), skills/dispatch/scripts/launch.py (how the default and `--model` are read, `check_provider`), skills/dispatch/models.md, skills/dispatch/launch.md; their tests
- How a build's current model is visible today: the loop record's model field and `hc get` labels/status; say in the report which source "each live build's model" uses and its limits (a same-session `/model` switch may not be recorded).


## Tickets
sk-hsb. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command line of the new show/set command and at `launch.py go` with fake `pi --list-models` and fake `hc`: set a listed model, next launch pins it and the loop records it; set an unlisted model, refused with the available names; show prints the default and each live build's model.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e53e604759d56eb01a230d13b9f380a1fed5c008: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The setting is per host and untracked: a small file under `${XDG_STATE_HOME:-~/.local/state}/dispatch/` (not `~/.config`, not a tracked repo file), so a usage limit needs no PR. When it is unset, fall back to the brief template's default line, which stays as the house default.
- Prefer a subcommand of an existing dispatch script if one fits (e.g. `launch.py model [show|set <provider/model>]`); otherwise one small script. Explicit `--model` on a launch still wins.
- models.md: limit switching points at the set command for new builds; moving a running build stays the existing same-session `/model` switch. Leave the Opus complex-slice and Fable stuck-review rules alone.
- Related: sk-aie (default to Neon once Pi lists it) becomes a one-command change after this; do not touch sk-aie.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/*.py and tests, skills/dispatch/brief-template.md, models.md, launch.md, SKILL.md lines about the model default.
- Never write the real state file or `~/.pi`; tests use temp HOME and XDG_STATE_HOME. Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-hsb devserve up`; otherwise use the launch owner hsb-build-model. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-hsb/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests pass; gates `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, recorded with the Done-when gate command.
- Report in the `pr` skill's shape (Summary, Evidence, Merge Danger), then `## Review notes`.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-hsb --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/hsb-build-model. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
