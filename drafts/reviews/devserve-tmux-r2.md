# Review r2: sk-bso devserve tmux backend

Worktree `/Users/ryanmessner/dev/foreman-worktrees/devserve-tmux`, branch `feat/devserve-tmux`, diff against 8136134. All changes are still uncommitted edits to tracked files. Line numbers are for `skills/devserve/scripts/devserve` unless the line names another file.

Verdict: **clean** (0 Critical, 0 Important, 4 Minor; none of them blocks the merge).

## Tests run by the reviewer

- `/usr/bin/python3` (3.9.6) `-m unittest discover -s skills/devserve/scripts`: Ran 66, OK (skipped=32).
- `python3.14 -m unittest discover`: Ran 66, OK (skipped=31).
- `DEVSERVE_INTEGRATION=1 /usr/bin/python3 -m unittest discover -v` (scratch `tmux -L devserve-test-<pid>`, `devserve_test_<pid>*` databases on localhost:5432): Ran 66 in 56.9 s, OK (skipped=2: the tomllib parity test on 3.9, and TemplateBenchmark, which I did not run because it reads the dev database). After the run there were 0 `devserve_test%` databases and no `devserve-test-*` tmux sockets.
- `ast.parse(..., feature_version=(3, 9))`: OK. New code uses only 3.9-safe APIs (`contextlib.nullcontext`, `Path.unlink(missing_ok=)`, `str.removesuffix`, `BufferedReader.read1`).
- `python3.14 scripts/check.py`: `58 skills, always-on ~2385/2500 tokens, 0 errors`.

## Requested fixes

| Fix | Done? | Code | Test |
|---|---|---|---|
| I1: `up` does not hold `devserve.lock` while it waits | done | `main` takes the lock only around `tool.up()` (:1182-1185). `up` returns after `put` + tmux launch + window update (:1009-1013). `await_up` waits without the lock (:1015-1027) and takes the lock again only to stop its own preview after Ctrl-C or a timeout (:1021). | test_integration.py:403: a second worktree's `up` and a `down` of the starting preview both finish in less than 30 s while the first migrate sleeps 90 s. The first `up` exits nonzero, the state is `stopped` and its database is gone. |
| I2: Linux does not break; gc finds old systemd databases | done | `*.service` main_units are removed with a warning (:276-280). Warnings go to stderr, but not for `ls --json` (:1162-1164). `gc_orphans` (:1093-1108) uses `owned_databases` (:734) and `orphan_identity` (:722-731). `drop_orphan` reads the comment again and checks it again before the DROP (:740-744). | test_devserve.py:116 (skip + warning, other bad entries still raise); :133, :138 (forged hash, unit/database mismatch, other app, empty and foreign comments); test_integration.py:458 (an orphan with a live worktree is kept, an orphan with a removed worktree is dropped, a forged comment is never dropped, `--stopped` drops the kept one); :480 (`ls --json` stays parseable with stderr merged). |
| M1: a cancel cannot split CREATE and COMMENT | done | `prepare` runs CREATE (or the template clone) and COMMENT inside `signals_blocked()`, and sets `created = True` inside the block (:786-794). A pending SIGTERM is delivered after the block, so `StartupCancelled` reaches the `except` with `created` true, and the rollback drops the database. Ownership checks are not weaker. | test_devserve.py:157 checks that both statements run with SIGTERM/SIGHUP/SIGINT blocked and that the mask is restored. Remaining gap (documented in the report): SIGKILL, or a COMMENT that fails, can still leave an uncommented database. |
| M2: `up` on a `starting` preview is idempotent | done | `('starting', 'up'): ('starting', ())` (:438). `up` returns `launched=False` (:999), the caller waits for the same preview and prints its URL. A second waiter's Ctrl-C does not stop the preview (:1020). | test_integration.py:420: both callers print the same URL and there is one `running` row. |
| M3: migrate and seed output is in the preview log | done | `run_logged` (:510-525) sends stdout and stderr through a pump thread to `Output`; `prepare` uses it for migrate and seed (:798, :800). Database-tool output stays suppressed in `run()`. | test_integration.py:429: stdout and stderr canaries and `exit 3` are in `devserve logs`. |
| M4 (optional): refresh_base never loses the base | done | Both RENAMEs run in one transaction (:849-852), the old base is kept as `<base>` + `RETIRED_SUFFIX` until the new name is in place, and a leftover retired copy is dropped only with the base mark (:823-829). | test_integration.py:585 (checks that no retired database remains after a refresh). |
| M5 (optional): one bad row does not stop gc | done | Per-row and per-app `try` (:1071-1087). Failures go to stderr, and gc exits 1 at the end (:1088-1091). | test_integration.py:438 (a 0644 env_file blocks one row; the other row is still dropped; a second gc cleans the rest). |

## Regression check

### Lock release in `up`
- `down` on a preview while `up` waits: `stop` sends SIGTERM to the confirmed pane pid. The launcher is in state `starting`, so it raises `StartupCancelled`, then terminates the child and rolls back a database it created. The waiting `up` then sees `stopped` (or `None` after `--drop-db`, :1034) and exits with an error. There is no path where the waiter reports success for a stopped preview.
- `gc` while `up` waits: the entry is written (`put`, :1009) under `devserve.lock` before any database exists. `gc_orphans` reads the registry under the same lock (:1095), so a starting preview's database is always "known" and is never treated as an orphan. A starting row is neither `stopped` nor `failed`, so gc skips it unless its worktree is gone.
- A second `up` of another worktree sees the starting entry's port as claimed (:1002-1003).
- The window between `put` and the window update (:1009-1012) reads as `stopped` to an unlocked `ls`, but every mutating command takes `devserve.lock`, so it cannot act on that state.

### gc of commented databases with no state entry
A drop needs all of these: the name matches `<app>_preview_<slug>_<12 hex>` for a configured app; the comment is exactly `devserve:v1:devserve-<app>-<slug>-<12 hex>.service:<64 hex>`; the 64-hex hash starts with the 12 hex from the name; and the unit is not in the state file. `drop_orphan` checks the comment again just before the DROP. The SQL name is regex-checked before interpolation. If `git worktree list` fails, the app's orphan pass stops before it drops anything (:1096-1097), so a git failure cannot make every worktree look "gone". I found no path that drops a database without both the name pattern and the ownership comment.

### Python 3.9
Covered above: the unit and integration suites pass on 3.9.6, and the AST check passes.

## Minor (no fix needed for merge)

- **N1. The Ctrl-C message is wrong for a second waiter.** When `up` only waits on another caller's starting preview (`launched=False`), Ctrl-C leaves the preview running (correct). But `__main__` still prints `interrupted; preview stopped` (:1204). Suggested: print the message only when the waiter stopped the preview.
- **N2. `gc --stopped` drops orphan databases of live worktrees with FORCE.** For a Linux systemd preview that still runs, this kills its connections. The docs say that old unit processes are not managed (configuration.md:116). This is acceptable for a one-time migration. Stop old units before you run `gc --stopped` on Linux.
- **N3. Orphan detection depends on a single state directory.** Two callers with different `DEVSERVE_STATE_DIR`/`XDG_STATE_HOME` values that share one Postgres would each see the other's previews as orphans. `gc` drops them if their worktree is gone, and `gc --stopped` drops them even when the preview is running. Such a split would already break `ls` and `down` between those callers, so this is not new risk in practice. It is worth one line in configuration.md.
- **N4. Late launcher after a 60 s `down` timeout.** `stop` continues after `wait_launcher_exit` times out (:1053). If a launcher is still in a long blocked CREATE (a large FILE_COPY without clone on slow disks), `down --drop-db` can remove the entry before the launcher finishes. The launcher then drops its own database (good), but its `registry.update` raises `unknown preview`. A fast `up` again on the same worktree in that window fails with a CREATE collision. This was mostly possible before. It is very unlikely with clone (0.4 s) or FILE_COPY (5.5 s) on this Mac.

## Spec

The acceptance table from r1 still holds. Linux runs, the live ReportSystem check (needs PR #352 and the one-time steps in the report) and the Caddy decision stay open, as the report says.
