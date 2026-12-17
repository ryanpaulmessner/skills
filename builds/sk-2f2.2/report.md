# sk-2f2.2 — devserve subfolder previews

Branch `fix/sk-2f2.2-devserve-subfolder`, reviewed against `f18a19e5de9fc7cbcf8412984f1686d87b772bc1`:

- `b786f990421b50365a74667ac882dc688ca38a88` Resolve preview app folders and report redacted setup failures
- `2b2fb8869f9961e134a04ead28a58b74ec995480` Preserve the failing step when database rollback also fails

`up` maps the registered path relative to the checkout into the target worktree. The app folder drives cwd, `ls` worktree, unit and database identity. The nearest enclosing registration wins; outside all registrations a single app wins, otherwise the error lists choices. Missing or redirected app folders fail closed. `gc` protects both current app and legacy root hashes. Updated devserve docs and the dispatch browser-check line. No lifecycle states or effects changed.

The worker sends the step and redacted stdout/stderr back to `up` through a private per-attempt file, not the public registry or a scrape of historical logs. Start logs stream with literal secrets masked; the error includes the last 100 lines. Redaction covers both inherited and generated DATABASE_URL, PG password values and effective env_file values; transformed secrets are not generally detectable. CLI failure still exits 1.

## Evidence

Before implementation, the linked-worktree CLI fixture failed migration from the root and returned only `preview failed: …; use logs, then down --drop-db`. Both refusal tests lacked paths. All four setup subtests failed before diagnostic changes; the start log exposed the synthetic canaries. The GC test initially missed the app hash. During review the combined migration/rollback failure reported only `create database failed: psql failed (exit 2)`; now the same CLI test sees both the migration and masked rollback messages.

## Standards

Minor fixed: `prepare` attached `stage` to arbitrary exceptions. The worker now tracks the step directly and runs cleanup through the declared rollback effect. No open findings. No scope exclusions.

## Spec

Important fixed: a second error from `drop_database` hid the first step and output. Covered by `test_rollback_failure_preserves_migration_diagnostic`. No open code findings. Live We Go Next confirmation deferred per brief.

## Risk

The safety fact is that root, sibling and app launches reuse one registry row, and orphan discovery retains both hashes. Level 5 CLI proof for reuse and cleanup on private tmux, level 4 for GC hash computation. `test_root_and_app_share_one_preview ... ok`, `test_gc_protects_app_and_legacy_root_identities ... ok`. Public `ls` excludes the diagnostic path. Failed starts and other step errors were checked for canaries in CLI output and logs. No open findings. Real systemd/PG behavior not judged: real units/databases prohibited. Recheck with `python3 -m unittest discover -s skills/devserve/scripts -p test_up.py` (6 passed).

## Final gate

- `DEVSERVE_INTEGRATION=0 python3 -m unittest discover -s skills/devserve/scripts`: Ran 52 tests, OK (skipped=34). 18 passed including six new tests with tmux 3.8, temporary config, linked repos, stub systemctl/psql and private sockets. Skipped 15 user-systemd/Postgres and 19 tmux/Postgres opt-in tests. No installed config mutations, live database or real unit operations.
- `python3 skills/dispatch/scripts/test_try_it_brief.py`: Ran 1 test, OK.
- `python3 scripts/check.py` here and in main: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- Main `docket check`: valid true, errors [], legacy_skipped 28, stale go mark warnings on sk-8d0 and sk-9ro.5.
- `git diff --check f18a19e5de9fc7cbcf8412984f1686d87b772bc1...HEAD`: clean. Pre-existing untracked `.pi/` untouched.

Remaining: coordinator owns publication, next We Go Next build verification and ticket close. No browser work or Herdr test terminals for this ticket.
