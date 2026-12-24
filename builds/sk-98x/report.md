# sk-98x report: accept docket's records_only verdict

Status: complete. Branch `feat/sk-98x-records-only`, HEAD `74017b6ae541a1751a28a8423ab4fa813c283efb`.

## What changed

- `skills/dispatch/scripts/closeout.py` `require_approval`: when `a.command == 'approved'` (ticket and `--pull` forms), it accepts `reason: records_only` with `approved: true` and `approved_at` null or absent, at the pinned head. Every other check is unchanged: exact key set, version, pull, 40-hex head equal to `gh pr view`'s head, and passing checks. `records_only` with `approved_at` set is refused. The printed command is the same pinned `gh pr merge <n> --merge --repo <o/r> --match-head-commit <sha>`. `hand-over` and `queue` refuse `records_only` exactly as today, per your option A. `approved <ticket>` logs the stage reason "docket allowed this head as records only" instead of "owner approved this head". To do this, `require_approval` returns the sentinel `RECORDS_ONLY` in the `at` slot; queue never sees it.
- `test_closeout.py`:
  - `test_approved_records_only`: both forms, with `approved_at` null or absent, print the pinned merge. Six cases refuse: `approved_at` set, a moved docket head, `approved: false`, `reason: records`, `reason: Records_only`, `approved: 1`, plus a `gh pr view` head that moved.
  - `FactoryStageTest.test_records_only_merge_logs_integrate`.
  - `test_hand_over_and_queue_refuse_records_only`: passes on the old and the new code, so it pins the unchanged behaviour.
  - The QUEUE fake gains `RECORDS_ONLY=<url>`.
- `.claude/skills/verify-merge-approval/`:
  - `world.py`: `World.pull_show` follows docket's `merge_verdict`/`allows_records`. If the owner path refuses, then into BASE (the work branch) on a records-only head, it answers `records_only` when checks pass and `checks_pending` otherwise. Start states gain the records-only heads (none, A, B), giving 576 start states.
  - `check.py`: `ExactRecord` also treats `records_only` with `approved_at` null or absent as exact. `VerifiedPin` and `ApprovedMerge` accept a commit that docket allowed as records only (`was_records`).
  - `mutants.py`: two old texts updated for the new wording. Three new mutants: closeout accepts `records_only` with `approved_at` set (the one the brief asked for), the guard does the same, and closeout accepts any reason when `approved` is true. All 22 mutants are caught.
  - `SKILL.md`: rule wording, scope and counts updated. Sync commits now: skills `ceb12d4`, dotfiles `f8996d2`, docket `bd3e985d` (docket PR 396's published head, where `allows_records` lives).
- `pi/house-guard/test.ts`: the docket-0my proposal's records cases. Every spelling is allowed for `records_only` with `approved_at` null or absent. A moved pin and `--auto` are blocked, and so are `approved: false`, a moved head, `approved_at` set and `reason: records`. It runs against the installed hook, which is identical to dotfiles f8996d2.
- `skills/dispatch/closeout.md` step 6: on a `records_only` verdict for the pinned head, `approved` prints the same merge; merge it and do not ask Ryan. It says when docket gives that verdict and that `hand-over`/`queue` still need Approve. The house AGENTS.md is untouched.

Commits:
- `ceb12d4` feat: closeout `approved` change and tests.
- `9c5d9a3` test: verify-merge-approval. It also contains the `pi/house-guard/test.ts` change; an index-lock race folded the staged file in.
- `74017b6` docs: closeout.md.

## Evidence

- The new tests failed before the closeout change: 4 subtests and the stage test were refused with "owner must press Approve". They pass after it.
- `check.py`: `check: no rule breaks`. 27,009 docket answers; 5 are accepted by each guard: `owner_approved` with `approved_at` absent, null or valid (3), and `records_only` with `approved_at` absent or null (2). The check is in about 30 s.
- `mutants.py`: 22 of 22 caught, including "require_approval takes records_only with approved_at set" and the guard version of it.
- `node pi/house-guard/test.ts`: `all ok` (428 ok).
- The `closeout.py gate` receipt at tip `74017b6` (base `2ef4678`) shows exit 0 for each gate. Command list, in order:
  1. `python3 .claude/skills/verify-merge-approval/check.py`
  2. `python3 .claude/skills/verify-merge-approval/mutants.py`
  3. `node pi/house-guard/test.ts`
  4. `python3 scripts/check.py`
  5. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` (719 tests OK)
  6. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` (719 tests OK)

  Output: `check_gate sk-98x: ok` / `gates feat/sk-98x-records-only: ok`.

## Review notes (against d0101409)

**Standards.** No Critical or Important findings.
- Minor, kept: `at` holds either a parsed time or the `RECORDS_ONLY` sentinel. The alternative was a 3-tuple return, which would also have edited queue's call sites, and the coordinator said not to change queue. The docstring documents the sentinel.
- Minor: closeout refuses `records_only` with `approved_at` set using the "press Approve" message, which is closeout's existing refusal for any malformed record. The dotfiles guard says "Unexpected approval response" instead.

**Spec.**
- `approved` prints the pinned merge for `records_only`: ✓
- It refuses `approved_at` set, a moved head, `approved: false` and other reasons: ✓
- `--auto` is the guard's concern: test.ts ✓
- `owner_approved` is unchanged: the existing tests pass unmodified.
- verify-merge-approval reports no breaks and catches every mutant, including the requested one: ✓
- closeout.md wording: ✓
- The dotfiles acceptance rule is matched exactly: approved true, reason in `{owner_approved, records_only}`, `approved_at` must be None for `records_only`, and the head equals the pin.

**Risk.**
- This loosens the merge guard, but only where docket already says `records_only` at the exact head. It is limited to `approved`.
- The only wire-format change is reading one new reason value.
- Concurrency: the check explores every order of up to 2 world changes, and records-only heads are now in the start states.

## Unverified / open

- The docket half (PR rpmessner/docket#396) is still OPEN. Until it is installed, docket never prints `records_only`, so nothing loosens. No live records PR was run end to end.
- Docket's later local commit `cbfea9bf` counts `builds/` as records alongside `tickets/`. closeout.md says "changes only `tickets/`", per the brief. If that docket commit lands, the line needs `builds/` added.

## Discovered work (for the coordinator to file)

- **queue and records_only:** `closeout.py queue`, with or without `--gate`, aborts the whole run when any candidate PR gets a `records_only` verdict. `require_approval` raises "owner must press Approve" for that URL; queue tolerates only missing and stale. So one records-only build PR stops every other queued merge. `test_hand_over_and_queue_refuse_records_only` pins this current behaviour. `hand-over` likewise refuses `records_only`.

## Sessions

No test sessions or child terminals were started; nothing to kill.
