# Brief: sk-xr6.5

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/xr65-repo-factory on feat/sk-xr6.5-repo-factory. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xr6.5`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xr6.5 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xr6.5 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-xr6.5/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-xr6.5/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xr6.5 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xr6.5/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-xr6.5 report] ~/dev/utils/skills/builds/sk-xr6.5/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Each tracked repo (skills, docket, dotfiles, form-engine) can carry a short factory file that names the repo and its local differences, and dispatch reads it. This build does the skills side and drafts the other three repos' files for their coordinators.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.5` and `docket show sk-xr6` in the main checkout.
- `docs/specs/factory.md`, decisions 2 and 4, and the open item "Exact layout of the factory folder and the per-repo file's name" (around line 131). `docs/specs/factory.design.md`.
- `factory/factory.yaml`, `factory/workers/*`, and `factory/schemas/import.schema.json` (OFS 0.2.0 import file: `source`, `path`, selectors, `x-` extensions). `PROVENANCE.md` says the schemas are vendored read-only.
- How dispatch finds the factory today: `skills/dispatch/scripts/launch.py` (`model show`, FACTORY_STEPS and factory loading), `coordinator-start` and `scripts/check.py`'s factory check, if any.
- Local differences to capture:
  - docket: the Mac check on `work_mac`; see `~/dev/utils/docket/AGENTS.md` and its `docket.toml`.
  - dotfiles: its hooks gate (`ci:hooks`, which now runs `pi/house-guard/test.ts`); see `~/dev/dotfiles/AGENTS.md` and `Taskfile`.
  - form-engine: read it if it's on this machine; otherwise mark its differences unknown.
  - The repos' own files are read-only for you.


## Tickets
sk-xr6.5. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` for the reader: tests that `launch.py` (or a small shared loader) finds the repo's factory file from the main checkout, validates it against the import schema (or the house subset you define), and fails clearly on a missing or invalid file. Use `codebase-design` for where the loader lives.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6ca64ede2e610894e2cc1b27917a33da7d38e6e6: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Settle the open layout item. Pick the per-repo file's path and name (for example `.factory/import.yaml` or `factory.repo.yaml`), keeping OFS 0.2.0 import semantics where they fit and `x-` keys for house differences. Say why, and record the decision in `docs/specs/factory.md` as decision 2's resolution.
- skills gets its own file in this build.
- docket, dotfiles and form-engine: write their drafts under `builds/sk-xr6.5/evidence/<repo>-factory.yaml`, with a one-paragraph note each for its coordinator. Don't edit other repos.
- A repo with no file keeps today's behaviour, so other repos don't break before their coordinators add one.
- Run both verify skills before committing: `python3 .claude/skills/verify-factory-stage-log/check.py` and, if it's present after merging main, `python3 .claude/skills/verify-merge-approval/check.py`.


## Scope and boundaries
Allowed:
- `factory/` (not `factory/schemas/`)
- the new per-repo file in skills
- the loader in `skills/dispatch/scripts` and its tests
- the factory check in `scripts/check.py`
- `docs/specs/factory.md` (the layout resolution only)
- `skills/dispatch` docs where coordinator startup reads the file
- `builds/sk-xr6.5/evidence/`

Off limits:
- other repos
- `factory/schemas/`
- running siblings:
  - sk-xr6.8 (t2xh) is adding the integrate edge and FACTORY_STEPS rows
  - sk-xr6.9 (t2xk) is adding publish-round FACTORY_STEPS rows
  - so leave FACTORY_STEPS and the graph edges alone
- `pi/house-guard/`
- `docs/specs/skillopt*` (sk-i4k.2)


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xr6.5 devserve up`; otherwise use the launch owner xr65-repo-factory. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xr6.5/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The loader tests pass, and the skills file passes the factory check.
- Three drafts with notes are in `builds/sk-xr6.5/evidence/`.
- The spec records the layout.
- Gates:
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.5 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr65-repo-factory. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
