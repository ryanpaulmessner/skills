# Brief: sk-xr6.8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/xr68-integrate-edge on fix/sk-xr6.8-integrate-edge. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xr6.8`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xr6.8 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xr6.8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-xr6.8/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-xr6.8/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xr6.8 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xr6.8/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-xr6.8 report] ~/dev/utils/skills/builds/sk-xr6.8/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
If a merge fails after `closeout.py approved`, and the build is then published again or sent back, the stage log follows it out of integrate. It no longer stays stuck at integrate while the PR waits for a new Approve.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.8` in the main checkout.
- `factory/factory.yaml`: `merge-approval` (it already goes back to `review` when the head changes) and `integrate` (only `to: close-out`).
- `skills/dispatch/scripts/launch.py`: `FACTORY_STEPS`, `factory_step`, the `round` path. `skills/dispatch/scripts/closeout.py`: `approved`, `publish` and their `factory_step` calls.
- `.claude/skills/verify-factory-stage-log/SKILL.md` (merged in PR 202). Run its `check.py` before and after your change.
- `skills/dispatch/closeout.md` **Sent back**.


## Tickets
sk-xr6.8. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the scripts with the fake docket. Write these first:
- `approved` logs integrate. Then `publish` again (a new head) logs integrate → review → publish → merge-approval, or the equivalent path your edge allows, all `graph: allowed`.
- `approved`, then a send-back round, logs out of integrate to correct with no off-graph step.
Then run the `verify-factory-stage-log` skill: the Finding A lines in `known-findings.txt` should now report GONE. Remove exactly those lines, and confirm `check.py` ends with only the known findings.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 38b8fc826948ada933af2ac6305ab3b5ca1c3d27: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Add one edge, `integrate` → `review`, with `when: The merge fails or the PR is sent back after approval; a new head needs review and a fresh Approve.` This mirrors the existing `merge-approval` → `review` edge for a changed head. Add the FACTORY_STEPS rows that take publish and round from `integrate` along that edge.
- Don't add other edges. If you find you need one, stop and report why.
- Keep the factory file valid. Run the factory check that `scripts/check.py` or the factory scripts already run.


## Scope and boundaries
Allowed: `factory/factory.yaml` (that one edge), `launch.py` FACTORY_STEPS and tests, `closeout.py` only if a call site needs it, `.claude/skills/verify-factory-stage-log/known-findings.txt` (and the model's `FactoryStageLog.tla` only if the generated tables don't pick the change up; say so).

Off limits:
- sk-sij is building in the `launch.py` round path (t2x5). Keep your edits to FACTORY_STEPS rows and their tests, so `publish` can merge.
- `pi/house-guard/` (sk-d4n).
- `docs/specs/` (sk-i4k.2).
- sk-xr6.9 and sk-xr6.10 come next and will also touch FACTORY_STEPS. Do only Finding A.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xr6.8 devserve up`; otherwise use the launch owner xr68-integrate-edge. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xr6.8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and `check.py` reports Finding A GONE with only the other known findings left.
- Gates:
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.8 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr68-integrate-edge. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
