# Brief: sk-vce

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/vce-model-fallback on feat/sk-vce-model-fallback. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-vce`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-vce --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-vce question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-vce/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-vce images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-vce/report.md, not inside this worktree. Then run `hc send t75 "[sk-vce report] ~/dev/utils/skills/builds/sk-vce/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
On a real provider usage limit, a running Pi build moves by itself (coordinator-driven, no owner pick) to the next model on an ordered fallback list, in the same session, and the switch is recorded in its loop (build, old model, new model, error). New launches skip models marked limited until a reset is reported or the reset time passes. With every listed model limited, nothing switches and the owner gets one question. models.md's fixed Astra→Opus step becomes the list.


## Read first
- AGENTS.md; `docket show sk-vce`; `docket show sk-hsb` (running sibling, see Decisions)
- skills/dispatch/models.md ("Detect a usage limit", Astra limit, pinning and the same-session `/model` + `/bifrost pin` switch), launch.md, recovery.md if it covers failed builds
- skills/dispatch/scripts/launch.py (model default, `check_provider`, loop record), go-state.py (how a stopped/error build surfaces at a wake), loop_record.py; their tests


## Tickets
sk-vce. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command lines with fake `pi --list-models`, fake `hc` (get/read/send) and temp XDG_STATE_HOME: a build whose terminal shows a 429 / usage-limit refusal on model 1 is switched in the same session to model 2 (sends `/model …`, `/bifrost pin` when installed, verifies the exact current model before the continuation) and the loop records the switch; a quoted example or launch model in the screen is not evidence; a new launch during the limit starts on model 2; all models limited → no switch, one `docket question` is proposed for the coordinator (the script prints it; it does not file it).

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e53e604759d56eb01a230d13b9f380a1fed5c008: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- A running sibling, sk-hsb (terminal t2j0, branch feat/sk-hsb-build-model), is adding a per-host untracked default-model setting under `${XDG_STATE_HOME:-~/.local/state}/dispatch/` plus a `launch.py model show|set` style command; it has not merged. Keep the fallback list and limit marks as separate files in that same directory (e.g. `fallback` one provider/model per line, `limited.json` with model, reason, until), and read the default model through one small function the coordinator can rewire to sk-hsb's at merge. Do not coordinate with t2j0; the coordinator merges whichever lands second.
- New-launch choice: an explicit `--model` wins; otherwise the default model unless marked limited, then the first unlimited model on the list.
- The switch is a coordinator command (e.g. `launch.py fallback <ticket>`), run on a build_error/stopped wake, that reads the build's terminal for limit evidence itself. Switching requires real provider limit evidence per models.md; otherwise it refuses and says why. The owner's hold still overrides; complex-slice and stuck-review picks stay as they are; never start a fresh build to escape a limit.
- Default list on a host with no Anthropic models in Pi: only listed models; skip unlisted entries with a warning.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/*.py and tests, skills/dispatch/models.md, launch.md, SKILL.md lines on limits.
- Never write the real state dir or `~/.pi`; tests use temp HOME and XDG_STATE_HOME. Create no docket records in the real repo. Send nothing to real terminals.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-vce devserve up`; otherwise use the launch owner vce-model-fallback. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-vce/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests pass; gates `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, recorded with the Done-when gate command.
- Report in the `pr` skill's shape (Summary, Evidence, Merge Danger), then `## Review notes`.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vce --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/vce-model-fallback. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
