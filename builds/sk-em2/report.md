# sk-em2 report

## Summary
- Pi's shell and file checks now refuse writes to docket owner records under `<data>/docket/records/<repo>-<hash>/`. Approvals there keep the approval refusal; other records get an owner-record refusal.
- Legacy `.git/docket/approvals` and `<data>/docket/approvals` stay refused. Ordinary files and non-record `<data>/docket/` files stay allowed.
- Pre-existing break fixed to match dot-78e: `test.ts` expected `scripts/sub/check` to be a lint-approval path. dot-78e (cf0a59e) limited approvals to the four gate scripts, so the test was stale. Fixed in its own commit.

## Commits (not pushed; no PR; no merge)
- `cd43a3e` fix(sk-em2): refuse shell and file writes to docket owner records in their new home (`check-file.py`, `test.ts`, `live.py`)
- `cbb0104` test(sk-em2): match lint approval to the four gate scripts (dot-78e) (`test.ts` only)

## Evidence
- `node pi/house-guard/test.ts`: exit 0, 384 ok. Before the change: 339 ok and 3 pre-existing FAILs. Against the original `check-file.py`, the new-layout cases gave 23 FAILs, so they exercise the change.
- `live.py` (at `cd43a3e`; no later change to it): exit 0.
  - `refused repo/.git/docket/go/demo-1` (legacy)
  - `allowed repo/notes.md`
  - `refused repo/.git/docket/approvals/demo/42/head.json` (legacy)
  - `refused data/docket/records/repo-1234abcd/go/demo-1` with `Docket owner records are written only by docket: ask the owner through a docket question.`
  - `refused data/docket/records/repo-1234abcd/approvals/demo/42/head.json` with the approval refusal.
  Both new-layout refusals come from `check-file.py` before the hook runs. The `BLOCKED: docket-owner.py:` prefix is the existing shared wrapper.
- Final gates via `closeout.py gate sk-em2` at HEAD `cbb0104`: `check_gate sk-em2: ok`, `gates fix/sk-em2-records-guard: ok`. The four recorded commands:
  1. `node pi/house-guard/test.ts`
  2. `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
  3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 672 tests, OK
  4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- The earlier run of the same 3.9 suite with the local 3.9 interpreter directly also passed: 672 tests, OK.

## Review notes
Standards: edits follow the file's style. `owned()` replaces three copies of the same substring test. Test additions follow the existing `expect`/`verdict` helpers.

Spec:
- Shell write to `<data>/docket/records/<repo>-<hash>/approvals/...`: refused. Covered: redirect, `cp`, `rm`, `mkdir`, `cd` then relative write, `bash -c`, `$VAR` and unset `$VAR`, `$(...)`, heredoc, `python -c`, `cp -t`.
- Another owner record (`.../go/<id>`): refused with the owner-record text.
- Legacy `.git/docket/approvals` and `<data>/docket/approvals`: still refused; all legacy cases unchanged and passing.
- Ordinary file and non-record `<data>/docket/` files: allowed (cases added).
- Fixed during the build: test paths containing a space needed quoting in my new cases. This was a test bug, not a guard change.

Risk:
- Persistence, wire formats, public APIs, shared config, concurrency: none changed. The checker stays single-run and fails closed.
- Open, over-refusal: `program()` and the `$` operand check match text. A heredoc or quoted `python -c` body that mentions `docket/records` is refused even when it writes an ordinary file. This is the same trade-off `docket/approvals` already has. A `$`-variable path naming `docket/records` is refused even when it isn't an owner record.
- Open, not covered: `rm -rf <data>/docket` (an ancestor of the records tree) is allowed, and it would remove the records. The brief allows non-record `<data>/docket/` writes, so I left it. Needs a decision if you want it refused.
- Open, not changed: `agy-hook.py` and `test_agy_hook.py` still refer only to `<data>/docket/approvals`. Not changed per the brief. Not part of these gates.

## Remaining work
- Decision on refusing `rm -rf <data>/docket` (see Risk).
- Docket-sh3.7 / dot-xpw: the new-layout refusal currently comes from `check-file.py` alone; the hook's own handling of the new paths is untested here.

## Discovered work (coordinator to file; not created here)
- Refuse ancestor deletes of `<data>/docket` that would remove owner records (open question above).
- `agy-hook.py` / `test_agy_hook.py` still only check `<data>/docket/approvals`.

## Try it
Not user-facing. Design: None; nothing a user sees changes. No preview, walkthrough or recording.
