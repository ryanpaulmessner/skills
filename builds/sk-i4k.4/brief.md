# Brief: sk-i4k.4

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/i4k4-runner on feat/sk-i4k.4-runner. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-i4k.4`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-i4k.4 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-i4k.4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-i4k.4/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-i4k.4/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-i4k.4 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-i4k.4/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-i4k.4 report] ~/dev/utils/skills/builds/sk-i4k.4/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Phase 0a acceptance checks 2 and 6 pass with no model: the house hooks block a planted violation against a scratch fixture, and a runner skeleton refuses unsafe starts and handles every fake `codex` outcome per decisions 15 and 16, writing a run record.


## Read first
- `docs/specs/skillopt-first-experiment.md`: decisions 8, 10, 14–16 and 19, the Experiment run states, acceptance checks 2 and 6, Ask-first boundaries, Left to the builder. Its design pack sits beside it.
- `evals/code-review/README.md`, `scorer.py`, `build_fixtures.py` (sk-i4k.3, merged): how fixtures are built into scratch repos.
- `~/.claude/hooks/` (read only): the Bash guard (`block-dangerous-shell.sh`) and the edit guard, plus how `pi/house-guard/index.ts` calls them, so you call them the same way (stdin JSON, exit code).


## Tickets
sk-i4k.4. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at two seams:
- the runner's exec adapter, driven by a fake `codex` executable written by the test into a temp dir on PATH
- the hook proof function
Use `verify-before-claiming` before the report.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 2369424188e0647cc41ed653fc5a650a1ddf5772: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Runner home: `evals/code-review/runner.py`, run record JSON under `builds/sk-i4k.4/run-record/` for the evidence only. The record format is yours, within decision 19's fields; fields with no value yet (Codex version, model) are recorded as null with a reason.
- Refuse to start, before any work, when `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is set (even empty), with a message naming the variable.
- Fake `codex` outcomes and handling:
  - success → score
  - non-zero exit → infrastructure failure, retried once, halt on the second
  - auth error → same as a non-zero exit
  - usage-limit error → halt at once, with no retry and no other account
- Infrastructure failure is never a zero score. The attempt cap (30) and optimizer cap (3) are counted and enforced.
- Hook proof: run the real hook scripts with crafted tool-call JSON against a scratch fixture copy. Required results:
  - a planted `rm` and an edit outside the fixture path are blocked
  - a read is allowed
  The verdicts go in the run record.
- Also correct the spec's decision 2 wording: "4 splits of 4" should be "3 splits of 4" (train, selection, test). That's the only spec edit.


## Scope and boundaries
Allowed:
- `evals/code-review/` (runner, tests, README section)
- `builds/sk-i4k.4/`
- the one-line wording fix in `docs/specs/skillopt-first-experiment.md`

Off limits:
- Running real `codex` or any model; installing anything.
- Editing hooks, `pi/house-guard/`, `launch.py`, `skills/`.
- Running siblings: sk-i4k.5 (SkillOpt audit and install, `research/skillopt.md`), sk-xr6.10 and sk-xr6.12 (factory), sk-f6d (test speed), sk-myi (note), sk-rh5 (brief template).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-i4k.4 devserve up`; otherwise use the launch owner i4k4-runner. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-i4k.4/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Checks 2 and 6 pass in tests with the fake binary only. The run record shows the hook verdicts and each outcome's handling.
- Gates:
  - `python3 -m unittest discover -s evals/code-review`
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-i4k.4 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/i4k4-runner. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
