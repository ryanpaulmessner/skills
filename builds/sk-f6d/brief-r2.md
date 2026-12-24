# Brief: sk-f6d

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/f6d-gate-time on perf/sk-f6d-gate-time. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-f6d`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-f6d --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-f6d question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-f6d/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-f6d/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-f6d images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-f6d/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-f6d report] ~/dev/utils/skills/builds/sk-f6d/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Skills builds spend less wall time in test gates, measured on a loaded machine, with both Python interpreters still checked before merge.


## This round
The runner works and the measurements hold, so keep both. Two fixes are needed before publish:

1. **Take the line out of `skills/dispatch/brief-template.md`.** That template is shared by every repo's builds, including docket, dotfiles and form-engine, so a skills-only suite command doesn't belong there. Skills' own gates now live in its repo factory file.
2. **Merge `main` into your branch.** PR 209 (sk-xr6.5) added `.factory/imports/house.yaml`. Its first `build` note names `python3 -m unittest discover -s skills/dispatch/scripts and -s scripts`. Change that note to the `run_tests.py` commands: system Python under `nice -n 19`, and the same under `uv run --python 3.9 --no-project python`, for `-s skills/dispatch/scripts` and `-s scripts`. Keep the YAML valid: `python3 skills/dispatch/scripts/repo_factory.py --require` must pass, and so must `scripts/check.py`.

Also add a per-module timeout to `run_tests.py`, so a hung module fails the gate with its name instead of hanging it. Use a default generous enough for `test_closeout` under load (for example 1800 s), plus a flag to change it, and a test.

Then re-record the gates with the commands in Done when and report as before.


## Read first
- `~/dev/utils/skills/CLAUDE.md` (Rules: the 3.9 minimum check); `docket show sk-f6d` in the main checkout.
- `notes/2026-12-19-research-pi-build-baseline.md` (gates are 60% of wall time; skills runs its suite twice at nice 19).
- `skills/dispatch/scripts/closeout.py`: `gate`, `publish`, how gates are recorded and rerun (gates.json), and any lock gates wait on.
- The slowest tests: run `python3 -m unittest discover -s skills/dispatch/scripts` with timing (for example a small runner that prints per-test durations) and list the top 20.


## Tickets
sk-f6d. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`diagnosing-bugs`-style measurement first: time each option on the same commit. Use `tdd` for any script change (gate runner, parallel runner).

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5bf0c99a19b23c7c281c7dd9475afd540cd685a6: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- No test is deleted or weakened to save time.
- Both the system Python and Python 3.9 run before merge.
- Pick from: parallel test processes, gate niceness, running 3.9 once at publish rather than in every build gate, splitting or speeding the slowest subprocess-heavy tests, caching uv's 3.9 environment. Measure each one you keep and say why.
- If the gate list in briefs changes, update `skills/dispatch` docs and the brief template's Done-when guidance in the same change.


## Scope and boundaries
Allowed: `skills/dispatch/scripts` (test speed, a parallel runner if needed), `scripts/` gate helpers, dispatch docs that name the gate commands, CLAUDE.md's Rules line on how 3.9 is checked (if it changes).

Off limits:
- Running siblings: sk-xr6.5 (factory per-repo file, loader), sk-xr6.10 (factory_step), sk-i4k.3 (`evals/`), sk-myi (research note).
- `pi/house-guard/` (dotfiles runs its test.ts).
- docket's gate lock (docket-ngi).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-f6d devserve up`; otherwise use the launch owner f6d-gate-time. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-f6d/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Gates:
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 scripts/check.py`
  - `python3 skills/dispatch/scripts/repo_factory.py --require`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-f6d --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/f6d-gate-time. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
