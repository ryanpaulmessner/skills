# Brief: sk-xr6.3

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/factory-model on feat/sk-xr6.3-factory-model. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xr6.3`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xr6.3 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xr6.3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-xr6.3/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-xr6.3/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xr6.3 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xr6.3/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-xr6.3 report] ~/dev/utils/skills/builds/sk-xr6.3/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`launch.py` takes the builder's harness and model from `factory/workers/builder/worker.md`. The fallback list, the Opus rule for complex slices and the Fable rule after three stuck review rounds come from `factory/factory.yaml` → `x-house.models`. `launch.py model set`, the per-host default file and the per-host fallback file go away. An explicit `--model` still overrides one launch. Out-of-quota marks in `limited.json` stay per host.


## This round

The review found one Important issue and three small ones. Everything else is accepted: the factory reader, `--complex` as the flag, the stuck-review Fable switch, the `model set` refusal, ignoring the old host files, and restart reading the factory.

1. **Important: merging this would move builds from Haiku back to Sonnet.** Ryan decided on 2026-12-18 that builds run on Pi with `anthropic/claude-haiku-5-5`. The host default file says so, but your change ignores that file, and `factory/workers/builder/worker.md` still says Sonnet. Make the factory carry his decision:
   - Set `factory/workers/builder/worker.md` to `harness: {type: pi, model: anthropic/claude-haiku-5-5}`.
   - Put `anthropic/claude-haiku-5-5` first in `factory/factory.yaml` → `x-house.models.fallback`, ahead of Sonnet. Keep the rest of the order.
   - Complex-slice and stuck-review rules don't change.
   - Run both factory checks afterwards: `python3 scripts/check.py`, and `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py`.

   Changing these files is within this ticket now, because the change records an owner decision. Say so in the report.
2. **Merge `origin/main` into your branch first** and resolve the conflicts. Main has moved:
   - **sk-syi** (PR 189) already replaced `models.md`'s "Never Sonnet or Haiku in Pi" with "Haiku 5.5 and Sonnet 5.5 are allowed Pi builders … Haiku 5.5 is the current default (Ryan, 2026-12-18)". Keep the meaning, and point the default at the factory's builder file instead of the host.
   - **sk-kq3** (PR 192) added `launch.py brief` and an adopted-build branch in `start()`. Keep both.
   - **sk-7r1** (PR 193) isn't merged yet. When it is, `publish` merges it and the coordinator resolves `restart_model()` in your direction, which is the factory. You don't need to do anything for it now.
3. **Missing `x-house` block:** give a clear message naming the block, with a test. The house guard blocks Python heredocs that write files, so use your edit tool instead.
4. **Stale lines you found** (now in scope):
   - `skills/dispatch/launch.md` line 20, about the host default: point it at the factory's builder.
   - `skills/dispatch/brief-template.md` line 1, `Default model: …`: rename the label so it no longer claims to be a default. Keep it working for whatever reads it, and say which label you chose.

Re-record the same three gates with `closeout.py gate`, add a short Round 2 section to the report and send the path.

## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.3` and `docket show sk-xr6` in the main checkout.
- `docs/specs/factory.md`, decisions 10 and 17; `docs/specs/factory.design.md`.
- `factory/factory.yaml` and `factory/workers/builder/worker.md`, now on main. Today the builder is Pi with `anthropic/claude-sonnet-5-5`, then Astra, then Opus.
- `scripts/check_factory.py`: reuse its stdlib loader, and don't write a second parser.
- `skills/dispatch/models.md`.
- `skills/dispatch/scripts/launch.py`: `model show` and `set`, default selection in `go` and `start`, `fallback`, and `restart`.
- `skills/dispatch/scripts/model_fallback.py`: `order()`, the default and fallback files, `limited.json`.
- sk-vat's merged first-turn limit marking (PR 182). It stays and should now read the factory.


## Tickets
sk-xr6.3. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the `launch.py` CLI with a fake `hc`. Write these tests first:
- Changing the builder model in a fixture worker file changes the next launch's model, with no other edit (check the `hc run` argv).
- `--model` overrides it for one launch.
- A limited default falls back through the factory's list, skipping limited entries.
- The complex-slice rule picks Opus.
- The stuck-review rule picks the newest Fable after 3 fix rounds.
- `model set` is gone, or refuses with a message pointing at the worker file.
- The old host default and fallback files are ignored, or migrated. Say which in the report.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 420a3094a7afd342819fc6f2a318923fcd7bf50a: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Host-specific limits (no Anthropic models, no agy on a host) stay dispatch procedure in `models.md`.
- The harness change rules for `restart` and `resume` don't change.
- **Overlap with sk-7r1, building now (t2v7):** it changes `fallback`'s Antigravity branch and makes `restart` without `--model` skip a limited recorded model, falling back to the host default or the first unlimited fallback. Whichever merges second has to bring that onto this ticket's source: on restart, the factory's builder model, then the factory's fallback list. If you reach that code first, write it against the factory and say so in the report. `publish` merges main into the branch, so expect a conflict in `launch.py` and resolve it in that direction.


## Scope and boundaries
Allowed:
- `launch.py` model selection, fallback and restart's model choice.
- `model_fallback.py`.
- `models.md`.
- Their tests.

Off limits:
- `factory/` (read only; changing the model is the owner's edit).
- `loop_record.py` (sk-xr6.2 is building it).
- `recheck.py` (sk-y8q).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xr6.3 devserve up`; otherwise use the launch owner factory-model. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xr6.3/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- A live check: with `hc get <address> --json`, the `argv` of a scratch launch shows the worker file's model. Change it in a scratch copy and launch again. Stop every scratch terminal afterwards.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.3 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/factory-model. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
