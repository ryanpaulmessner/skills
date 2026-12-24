# Brief: sk-vat

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/model-choice on fix/sk-vat-model-choice. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-vat`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-vat --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-vat question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-vat/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-vat/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-vat images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-vat/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-vat report] ~/dev/utils/skills/builds/sk-vat/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A new build never starts on a model that's out of quota. A usage limit seen on a build's first turn is marked straight away, so the next launch skips that model. Each repo can name the models to try, in order, ahead of the host list. The template default is only the last resort.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-vat` in the main checkout.
- `skills/dispatch/scripts/launch.py`: `default_model()` (~line 391), `launch_model()` (~line 538: already skips a model marked in `limited.json`), `start()` startup confirmation, and `fallback`/`switch()`.
- `skills/dispatch/scripts/model_fallback.py`: `order()` (the host list `~/.local/state/dispatch/fallback`), `limits()`, `update()`, `choose()`, `refusal()`.
- `skills/dispatch/brief-template.md` line 1 (`Default model: google-ai-ultra/gemini-4-neon`) and `models.md` (Billing and fallback).
- On this host Pi's Neon (monthly allowance) and Codex are limited, and `limited.json` doesn't exist: nothing was ever marked. agy Neon models and `anthropic/claude-sonnet-5-5` work.
- Optional: ask work_mac's owner chat (`hc send work_mac/t19 "[sk-vat] from skills build <your address>: …"`) what default model and fallback file work_mac had when approved work failed there. Wait up to 15 minutes for a reply, and carry on without it if none comes.


## Tickets
sk-vat. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through `test_launch.py` / `test_model_fallback.py` with fakes:
- With a per-repo list and the default marked limited, `launch.py go` without `--model` picks the first unlimited entry in the repo list, then falls back to the host list, then to the default.
- A new build whose first turn fails with a usage limit (a native error status or a screen refusal) gets that model marked in `limited.json`. The launch reports it, and doesn't silently retry on another model.
- An unmarked default is still used.

Use `writing-for-agents` for `models.md`. Live sessions are optional (`pi --model anthropic/claude-sonnet-5-5`).

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d0b02054d3e03d89a9b1585499d1f3efdccac209: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Per-repo list location: a file in the main checkout that the coordinator owns and that's committed, for example `.agents/dispatch-models` with one `provider/model` or `agy:model` per line in the same format as the host list. If the repo's docket config is a better home, ask me first.
- Precedence: explicit `--model`, then the per-repo list, then the host default and host list, then the template default.
- Don't change `brief-template.md`'s default value; owner-set defaults are Ryan's. Only say in `models.md` that the template default is the last resort.


## Scope and boundaries
Allowed: `launch.py` (`default_model`, `launch_model`, startup confirmation marking), `model_fallback.py` (`order`, marking helpers), their tests, and `models.md` (one paragraph). Off limits: docket, `~/.claude/hooks/`, real `builds/*`, the host's real `~/.local/state/dispatch` files (use a temp `XDG_STATE_HOME` in tests), live builds. Siblings running:
- sk-0l2: `launch.py` `fallback` send path, plus `models.md`'s in-place switch paragraph.
- sk-z5v: a new recheck script that reads `limited.json` marks.
- sk-flt: `model_fallback.choose()` "propose once" question scope, `go-state.py`.

Keep your `choose()` edits minimal, and expect to merge.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-vat devserve up`; otherwise use the launch owner model-choice. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-vat/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vat --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/model-choice. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
