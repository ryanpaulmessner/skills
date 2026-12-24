# Build Report: sk-e6j

## What changed
- `skills/dispatch/brief-template.md` (line 7): added `pi --model {model}` to the authorized read-only test-session command (`hc run --bg`, `pi --model {model} --tools read --no-mcp --no-skills --no-context-files --no-session`), leaving flags, labels, and session cap unchanged.
- `skills/dispatch/scripts/launch.py`:
  - `prepare` (line 484): passed `model=model` (resolved launch model) to `template.format(...)`.
  - `prepare_round` (line 732): passed `model=fields['Model']` (latest model from `loop_record.read`) to `template.format(...)`.
- `skills/dispatch/scripts/test_launch.py`:
  - `test_prepare`: asserts the default model appears in the rendered test-session command and no literal `{model}` remains.
  - `test_brief_pins_model_on_test_sessions`: verifies explicit `--model first/model` in `prepare`, and verifies `round` uses the updated model (`second/model` via `- Restart model: second/model` in `loop.md`) rather than the launch model, with no literal `{model}` remaining.

## Commit
- `c3b28ca181b8f51c76f7c66e42fc58a27c511ef9` (`c3b28ca`) — `Pin build model on brief read-only test sessions (sk-e6j)`

## Evidence
- **TDD (red → green):**
  - Before editing `brief-template.md` and `launch.py`, both `test_prepare` and `test_brief_pins_model_on_test_sessions` failed (`AssertionError` — `--model <model>` not found in rendered brief).
  - After editing, both passed (`Ran 1 test ... OK` each), and full `test_launch.py` passed (`Ran 102 tests in 83.191s, OK`).
- **Writing-for-agents lookup check (5 reps, fresh read-only interactive pi on `google-ai-ultra/gemini-4-neon`):**
  - Rendered `brief-template.md` to `/tmp/sk-e6j-lookup-brief.md` with `model="acme-ai/test-model-9"` and `ticket="demo-1"`.
  - 5/5 sessions (`t2kf`, `t2kg`, `t2kh`, `t2kj`, `t2kk`) converged on the exact command:
    `hc run --bg --label ticket=demo-1 --label scratch=1 -- pi --model acme-ai/test-model-9 --tools read --no-mcp --no-skills --no-context-files --no-session`
  - All five scratch sessions were stopped with `hc kill` (removal left to coordinator): `t2kf`, `t2kg`, `t2kh`, `t2kj`, `t2kk`. Temp file `/tmp/sk-e6j-lookup-brief.md` removed.

## Review findings (`959db43f1be07148398888089d040d0d32a2e5ac...HEAD`)
- **Standards:** Ready. 0 findings (fixed: 0, open: 0). Minimal diff across the 3 allowed files, Python 3.9+ compatible, no stray edits or comments. Declined to judge: `loop_record.py` model-switch line variants (`sk-xt9` scope).
- **Spec:** Ready. 0 findings (fixed: 0, open: 0). Matches `sk-e6j` and brief decisions (`prepare` uses launch model, `prepare_round` uses `fields['Model']`, Pi global settings / session count / tools untouched). Declined to judge: next live post-merge build launch.
- **Risk:** Ready. 0 findings (fixed: 0, open: 0). Safety fact: `prepare` and `prepare_round` in `launch.py` are the only callers formatting `brief-template.md` (verified by repo-wide grep), and every non-`--self` build writes `- Model:` in `prepare` while `prepare_round` rejects `--self` records. Cleared: `test_try_it_brief.py` reads the template raw; `scripts/check.py` passes.

## Final gates
Recorded at passing HEAD `c3b28ca181b8f51c76f7c66e42fc58a27c511ef9` via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-e6j --gate "python3 -m unittest discover -s skills/dispatch/scripts" --gate "uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts" --gate "python3 scripts/check.py")
```
Output:
```text
check_gate sk-e6j: ok
gates chore/sk-e6j-scratch-model: ok
```

## Remaining work
None.
