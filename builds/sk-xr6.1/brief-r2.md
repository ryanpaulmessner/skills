# Brief: sk-xr6.1

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/ofs-factory on feat/sk-xr6.1-ofs-factory. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xr6.1`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xr6.1 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xr6.1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-xr6.1/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-xr6.1/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xr6.1 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xr6.1/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-xr6.1 report] ~/dev/utils/skills/builds/sk-xr6.1/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Skills has a shared Open Factory Spec (OFS 0.2.0) factory: the 11-stage blueprint from the design pack, a coordinator worker (workerRole: foreman), a builder worker, and x-house rules. A check script validates the factory against the pinned OFS 0.2.0 schemas and walks its stage graph, and the skills gate runs that check. Nothing reads the factory yet.


## This round

The review found one Important issue. The rest is accepted.

1. **Important: the factory states yesterday's default model.** While this build ran, Ryan changed this desktop's default for new builds to `agy:gemini-4-carbon-medium`: a cheaper Google model, for now. `launch.py model show` prints `Default: agy:gemini-4-carbon-medium`. The ticket asks the factory to state today's default, so:
   - `factory/workers/builder/worker.md`: `harness.model: gemini-4-carbon-medium`.
   - `factory/factory.yaml` `x-house` fallback: mirror what this host actually does. That's the default first, then the fallback file's entries. The file at `${XDG_STATE_HOME:-~/.local/state}/dispatch/fallback` is empty here, so `launch.py` uses its built-in list: `openai-codex/gpt-6.3-astra`, then `anthropic/claude-opus-5-5`. Drop `gemini-4-neon-high` from the order: it's the costlier model Ryan moved away from. Keep the complex-slice Opus rule and the stuck-review Fable rule as they are.
   - If any comment, test or report line names Neon high as the default, update it too.

Re-run both checks:
- `python3 scripts/check.py`
- `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py`

Re-record the gates from Done when, plus that schema command, with `closeout.py gate`. Add a short Round 2 section to `builds/sk-xr6.1/report.md` and send the path.

## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.1` and `docket show sk-xr6` in the main checkout.
- The approved spec and design pack are not on main yet: they're uncommitted in the main checkout and will publish in a records PR. Read them from the main checkout by absolute path, and don't copy them into your branch:
  - `~/dev/utils/skills/docs/specs/factory.md`
  - `~/dev/utils/skills/docs/specs/factory.design.md` (the Proposed stage graph)
- The OFS 0.2.0 schemas: find the spec's upstream repo, and pin the schemas at a recorded commit, vendored read-only in a folder the check reads. Upstream sources for skills live read-only in `~/dev/utils/skill-sources/`; follow the repo's provenance rules if you vendor anything.
- `scripts/check.py` (the skills gate) and its tests, so you know how to add the factory check to the gate.


## Tickets
sk-xr6.1. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the check script's CLI:
- The real factory passes.
- Each fixture fails with a clear message: an unreachable stage, a missing worker, and an unknown key without the `x-` prefix.
- A standard JSON Schema 2020-12 validator accepts `factory.yaml` and each worker's frontmatter against the pinned schemas. If the validator library isn't available in a stdlib-only Python 3.9 run, ask me before adding a dependency.

`scripts/check.py` runs the check, and a failing factory fails the gate.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 17f5e3aca143daceed05d448424c384cde80fe4f: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Stages, in order: select, prepare, design (visible changes), build, review, correct, try-it (visible changes), publish, merge-approval, integrate, close-out.
  - Gates reuse Go, design questions, and Approve on the Pull requests screen.
  - Coordinator harness: claude-code. Builder: harness agy, model Gemini Neon high (today's default).
  - Shape: the Proposed stage graph in the design pack.
- New files only: no change to dispatch behaviour, `launch.py`, docket or Herdr.
- Put the factory where the spec says. If the spec doesn't fix a path, use one shared folder at the repo root (for example `factory/`) and say which in the report.


## Scope and boundaries
Allowed: the new factory folder, the check script with its fixtures and tests, vendored schemas with provenance, and `scripts/check.py` (one call into the check). Off limits: `skills/dispatch/*` (later tickets), `launch.py`, docket, `docs/specs/*` (records PR). Siblings running: sk-j54, sk-8uy, sk-9mt and sk-d8o. sk-vat is in review. None of them touch these files.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xr6.1 devserve up`; otherwise use the launch owner ofs-factory. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xr6.1/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The check passes on the factory and fails on each fixture, and the gate runs it.
- The report names the OFS schema source and the pinned commit.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s scripts`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.1 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/ofs-factory. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
