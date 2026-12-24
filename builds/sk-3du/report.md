# sk-3du report: home path scrubbed from tracked records, gated

Branch `chore/sk-3du-home-path`, worktree `~/dev/utils/3du-home-path`. Not user-facing (no Design, no preview, no Try it). Not pushed, no PR.

## Summary

- Rewrote the home prefix to `~` in 227 tracked files under `builds/`, `tickets/`, `docs/`, `notes/`, `research/` (937 lines). Nothing else changed.
- `scripts/check.py` now reports `FAIL home path in <file>: write it as ~` for any tracked record under those folders that contains the current home prefix. It uses `Path.home()` at run time and skips when that is `/` or empty.
- `skills/dispatch/closeout.md`: a short paragraph telling other repos they can run the same one-time rewrite and add a similar gate.
- Git history is not rewritten.

## Commits

- `a2f6945` chore(sk-3du): rewrite home path to ~ in tracked records
- `17164b9` feat(sk-3du): gate fails on the home path in tracked records
- `c3507d3` docs(sk-3du): note the home-path rewrite for other repos

## Evidence

Count before (HEAD c8feca1), `git grep -c "$HOME" -- builds tickets docs notes research | wc -l`: **227** files (the brief said about 222; 937 matching lines in total).

Count after (HEAD c3507d3): **0**.

Rewrite verification: for all 227 files, `HEAD` content with the prefix replaced by `~` (same boundary rule as dispatch `sync-main.py` `scrub`) equals the working file byte-for-byte. Mismatches: 0. No file outside the five folders changed.

New test, red before the gate was written: `test_home_path_in_tracked_record_fails_gate` failed with `0 != 1` (no error reported). Green after: `test_home_path_in_tracked_record_fails_gate` and `test_tilde_home_in_tracked_record_passes_gate` pass (`Ran 14 tests ... OK`).

## Review notes

Diff reviewed against c8feca1 (Standards, Spec, Risk, run in this session without subagents).

- **Standards: no Critical or Important findings.** Gate follows the existing `FAIL` line and summary convention. The scan regex is a copy of dispatch's `scrub` rather than an import, so `check.py` does not depend on dispatch scripts. Keep the two in step if either changes.
- **Spec: all listed tickets and Done criteria met.** Tickets were not changed. Owner notes in `tickets/*.md` were touched only in path text, as the brief allows.
- **Risk:**
  - Persistence/wire formats/public APIs: none changed. Only path text in committed records.
  - Concurrency: none.
  - Shared config: none.
  - Open, low: `home_path_errors` returns no errors when the root is not a git checkout (nothing is tracked, so nothing can leak). Intentional, noted here for the owner.
  - Open, owner decision: the path remains in past commits. Git history was not rewritten, per the brief.

## Remaining work

None in scope.

## Discovered work (not filed; coordinator to file if wanted)

- `scripts/test_sync.py` prints `filed sk-new: Review source` on every unittest run. Its `docket new` call is mocked, so nothing is filed. The stray line comes from `sync.py`'s print when the mock returns a fake id. Test noise only; pre-existing, not touched here.
- The skills main checkout (`~/dev/utils/skills`) has uncommitted changes from sibling builds (`.claude/settings.json`, `builds/*`, `tickets/*`). Not mine; left alone.

## Final gates

Run at HEAD `c3507d3`, worktree clean afterwards.

- `python3 scripts/check.py`: exit 0. `68 skills, always-on 16438 chars = ~4109/4200 tokens (old measure 2469), 0 errors`
- `python3 -m unittest discover -s scripts`: exit 0, `OK`
- `uv run --python 3.9 --no-project python -m unittest discover -s scripts`: exit 0, `OK`

Recorded with `closeout.py gate sk-3du` (run from `~/dev/utils/skills`, against `~/dev/utils/3du-home-path`):

```
check_gate sk-3du: ok
gates chore/sk-3du-home-path: ok
```

Gate commands, in order: `python3 scripts/check.py`; `python3 -m unittest discover -s scripts`; `uv run --python 3.9 --no-project python -m unittest discover -s scripts`.

## Try it

None: not user-facing. No preview, walkthrough or recording.
