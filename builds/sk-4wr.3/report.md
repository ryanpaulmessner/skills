# sk-4wr.3 — Pi turn-end checks

Commit `911f437e96337af469e0abdec380d0656379e17b` on `feat/sk-4wr.3-pi-turn-end` in `~/dev/utils/piturnend`. No push, ticket changes or installation. Pre-existing untracked `.pi/` untouched.

`pi/house-guard/index.ts` runs both shared programs through `hook-python.sh --stop` with the configured 5/15 second timeouts. The hooks decide roles. A JSON block on success or exit 2 with stderr feeds Pi one custom message and requests one continuation. Failures and warnings go into agent context without requesting work. `agent_settled` resets the re-entry guard. For question-like output the adapter projects successful current-prompt Bash calls into temporary private Claude JSONL for recorded-asks, then removes it. No pre-command behavior changed. Updated `test.ts` and the reference in `AGENTS.md`.

## Evidence

Pi 1.8.0, `/usr/lib/pi-coding-agent/docs/extensions.md:665`: “`agent_before_settle` is the final actionable boundary: it can append session entries and request one continuation.” The binary distribution lacks declarations; the matching `@earendil-works/pi-coding-agent@1.8.0` package's `dist/core/extensions/types.d.ts:820-827` defines `BoundaryResult` with `entries?: SessionBoundaryDraft[]` and `continue?: boolean`.

Interactive read-only scratch Pi with an isolated agent directory and loopback model: t27y probed the API before implementation (two completed `agent_before_settle` events then one `agent_settled`); t27z tested the adapter and t280 repeated on the committed head. All three labelled scratch=1 and ticket=sk-4wr.3, no role, stopped with `hc kill`; removal left to coordinator. Both fake hooks each received exactly once per adapter run:

```json
{"hook_event_name":"Stop","stop_hook_active":false,"cwd":"/tmp/tmp.DA4KK4rzuG/repo","last_assistant_message":"Question?"}
```

The fake recorded-asks always blocked. The second model request ended in `{"role":"user","content":[{"type":"text","text":"probe-reason"}]}`. Screen showed `Question?` then `continued`. Assertions on recorded requests and hook counts passed. No real labelled pair tested, as required.

## Standards

Reviewed `git diff b2434b2d4bdd4f8a9455372321b049a0097e4345...HEAD` locally. No open findings. The adapter uses Pi's own settlement lifecycle and one re-entry guard; no duplicate role logic. Fixed test isolation: an inherited terminal ID with no hc on the fixture PATH caused 34 role refusals; the merge fixture now isolates identity and answers the installed hook's `pull checkout` lookup before `pull show` (29 failures before updating the stub).

## Spec

No open findings. Red tests caught absent continuation, missing failure notice, absent transcript and Python's exit 2 for a missing script. Fixed with the boundary result, notices, transcript projection and readability check respectively. Fake shell guard refusal reaches Pi's bash tool unchanged. Actual label classification belongs to dotfiles and wasn't re-reviewed.

## Risk

Bounded re-entry proven in running Pi and by tests. Passing hooks do not add context, and existing boundary proposals survive a block. Transcript fixture checks successful vs failed calls and cleanup. Residual: projection only includes commands still in Pi's context; compaction could omit an earlier ask and cause an extra reminder. A hard process kill during a hook could leave a private temporary transcript. No critical or important issues open.

## Final gates

- `nice -n 19 node pi/house-guard/test.ts`: `all ok` (Stop block/pass, bounded re-entry, failure, exit 2, malformed output, missing script, transcript, role refusal and existing checks).
- `nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 353 tests in 151.326s`, `OK`.
- `nice -n 19 python3 -m unittest discover -s scripts`: `Ran 7 tests in 0.200s`, `OK`.
- Repeated both with `nice -n 19 uv run --python 3.9 --no-project python`: 353 and 7 OK.
- `git diff --check` clean. Main checkout `docket check`: valid, errors [], legacy_skipped 28. Commit hook warned about unrelated sk-g3x lacking Go.

Remaining: coordinator publication and eventual live pair trial. No UI change.
