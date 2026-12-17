# sk-t9u.1 — build complete; publication decision outstanding

Branch `feat/sk-t9u.1-sync-main` against `9a33fcf3f44a0cd567e3c0d84ff65de962808dd4`:
- `129e37cb2f5271b9690b56802e25234a3485b2d7` command, CLI tests, Close out step 7.
- `f965ffdebb356576d4ff0f04198c9073fadc6704` review fixes and regression tests.

`skills/dispatch/scripts/sync-main.py [repo-path] [--dry-run]` checks the main checkout and remote default, fetches, plans and fast-forwards to the fetched commit. For colliding records it backs up files externally and aligns their index entries with the incoming blobs before merging. This drops identical local changes and leaves newer answers in place without a missing-file interval. The script verifies HEAD and record bytes. Dry-run fetches into temporary object storage without updating checkout refs or FETCH_HEAD. Normal fetch updates Git's fetch metadata even on a later refusal; rollback covers checkout files, index, ORIG_HEAD and branch tip, not fetch metadata or reflogs.

## Try it

From this build checkout, run `python3 -m unittest -v skills/dispatch/scripts/test_sync_main.py`. Expect 13 passing cases in disposable Git repos, including a plain merge blocked by an identical untracked ticket, a successful sync, and rollback after a real fast-forward. No real checkout used as a sync target.

## Evidence

Observed all six required cases red first: ordinary merge rejected tickets/t and questions/q, missing already-level line, unmanaged conflict returned 1 instead of 2, injected post-merge failure returned 2 instead of restoring, and dry-run was unrecognized. Tests now check contents, index and HEAD, including unrelated settings, excluded evidence and remote rename. Fake hc/docket/gh on PATH. No terminals started.

Final gate:
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 46 tests in 4.459s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], warnings: stale go marks on closed sk-8d0 and sk-9ro.5 (not changed).
- `git diff --check` passed. Pre-existing untracked `.pi/` left alone.

## Standards

Important, fixed: the transaction in `sync-main.py` originally encoded failure paths in nested exception handlers. `TRANSACTION` and pure `step` now declare phase effects, rollback and backup retention. Standard library only, CLI seam, one Close out sentence. No outstanding findings.

## Spec

Important, fixed: `plan` omitted noncolliding records. Regression now checks both a tracked answer and untracked build report. Overlapping staged changes, hidden index entries, submodules and unsafe type changes refuse rather than discarding index state. No outstanding findings. Publication deliberately excluded by brief.

## Risk

Critical, fixed: `restore` previously unlinked any formerly absent file, including a late answer that blocked merge. The injected late-answer test failed with the answer missing, now passes. Rollback checks incoming blob identity before removing new files and avoids rewriting unchanged records (hard-link test). Hidden edits refuse in preflight. No outstanding Critical/Important findings. Assumes one Git writer and normal checkout filters; not crash recovery for power loss, SIGKILL or simultaneous Git operations. If rollback itself fails the backup directory is retained and named. No live coordinator or remote-host trial per brief.

## Owner decision for coordinator

1. Ride in the next feature PR: least process, unrelated review noise and delayed publication.
2. **Recommended: a small records-only PR at epic close or session handoff.** Keeps feature reviews focused, batches approvals, uses existing branch protection.
3. Have docket keep records outside feature branches: strongest separation, requires a storage/sync design first.

Ask the owner and record his choice on sk-t9u.1 before closing. No push, PR or merge of this branch.
