# Report: sk-xt9

## What changed
- `skills/dispatch/scripts/loop_record.py`
  - Extended `apply_restarts` to overlay `Model` from `- (?:Restart|Fallback|Switch) model: (.+)` (compatible with `sk-vce`'s `Fallback model:` in either merge order) and `Coordinator` from `- Switch coordinator: (.+)`.
  - Added `loop_record.py update <ticket> [--model <provider/model>] [--coordinator <address>] [--recovery <text>]` CLI subcommand:
    - Runs from the ticket repo main checkout and appends only (`- Switch model:`, `- Switch coordinator:`, `- Recovery:`), never rewriting or deleting existing lines.
    - Uses `fcntl.flock(LOCK_EX | LOCK_NB)` on `loop.md` (same lock as `launch.py`), verifying `st_nlink == 1`, `Tickets` ownership, and `loop_record.read` validity before appending.
    - Validates `--model` as `provider/model` listed by `pi --list-models <provider>` (rejecting the `provider/model` header row), `--coordinator` as a live `hc` address via `hc get <addr> --json` (`state == "live"` and exact `address` match), and `--recovery` as non-empty single-line text.
    - Added isolated-mode (`python -I`) `sys.path` setup so `loop_record.py` can be invoked directly through symlinks.
- `skills/dispatch/scripts/test_loop_record.py`
  - Added unit and CLI tests covering: model switch twice (latest model returned, one `- Model:` line), coordinator change twice (latest coordinator returned, one `- Coordinator:` line), recovery note and combined updates (including missing trailing newline), combination with `sk-vce`-style `Fallback model:` and `Restart model:` lines, invalid input rejection without modifying `loop.md`, flock contention, worktree refusal, `python3 -I` symlink startup, and end-to-end validation with the real `docket doc show loop` binary.
- `skills/dispatch/models.md`
  - Replaced "Keep the error and model in the loop record." and updated the Pinning switch paragraph to name `python3 "$D/loop_record.py" update <ticket> --model <provider/model>` (with `--recovery "<error>"`/`--recovery "<reason>"`) and prohibit editing `loop.md` by hand.
- `skills/dispatch/recovery.md`
  - Replaced "Update the loop record." with `python3 "$D/loop_record.py" update <ticket> --coordinator "$HC_TERMINAL_ID" --recovery "<note>"` and prohibited editing `loop.md` by hand.

## Evidence
- Focused tests: `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_loop_record.py'` (13 tests, OK) and `test_isolated_imports.py` (2 tests, OK).
- Real `docket` validation: `test_real_docket_doc_show_accepts_updated_loop` ran `docket doc show loop demo-1 --json` on a temp repo after `Fallback model:`, two `Switch model:` updates, a `Switch coordinator:` update, and a `Recovery:` note — exited 0 and `loop_record.read` returned the latest model and coordinator.
- `writing-for-agents` lookup check (5/5 reps converged on exact `loop_record.py update` commands for both model switch with error and post-restart coordinator + recovery note):
  - First batch (`t2k0`, `t2k1`, `t2k2`, `t2k3`, `t2k4`) hit Codex usage limit on default model; stopped with `hc kill`.
  - Second batch (`t2k5`, `t2k6`, `t2k7`, `t2k8`, `t2k9`, `google-ai-ultra/gemini-3.5-flash-lite`, read-only `--tools read --no-mcp --no-skills --no-context-files --no-session`): 5/5 converged; stopped with `hc kill`. All 10 scratch terminals stopped (`hc ls --label ticket=sk-xt9 --label scratch=1 --json` shows `terminals: []`).

## Review findings
- **Standards**
  - Fixed (Important): `check_model` could have matched the `provider model` header row of `pi --list-models` if passed literal `provider/model`. Added explicit rejection and test coverage.
  - Fixed (Minor): Tightened `check_coordinator` and `ticket` validation to reject leading `-` flag injection. Added test coverage.
  - Open: None.
- **Spec**
  - All ticket (`sk-xt9`) and brief requirements verified: append-only history, `docket doc show loop` validity, `loop_record.read` overlay with `Restart|Fallback|Switch`, flock locking, `pi --list-models` and live `hc` validation, and doc updates in `models.md` and `recovery.md`.
  - Open: None.
- **Risk**
  - Persistence: append-only under exclusive non-blocking `flock`; existing lines are never truncated or rewritten.
  - Wire formats: `Switch model:`, `Switch coordinator:`, `Recovery:` land in `docket doc show loop`'s `unknown` list; `Restart|Fallback|Switch` regex merges cleanly with `sk-vce`.
  - Public APIs & concurrency: existing `loop_record` functions keep their signatures; subprocess checks run before acquiring the file lock.
  - Open: None.

## Remaining work
None.

## Commit
- `0d91f0b8d6c579783d7ac19114da0b88b6b4c7c1` on `chore/sk-xt9-loop-switch`

## Final gates
Recorded at HEAD `0d91f0b8d6c579783d7ac19114da0b88b6b4c7c1` via:
```sh
(cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xt9 --gate 'python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts' --gate 'python3 scripts/check.py')
```
Output:
```
check_gate sk-xt9: ok
gates chore/sk-xt9-loop-switch: ok
```
