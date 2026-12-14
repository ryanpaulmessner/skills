# Review r1: sk-bso devserve tmux backend

Worktree `/Users/ryanmessner/dev/foreman-worktrees/devserve-tmux`, branch `feat/devserve-tmux`, diff against 8136134 (all changes are uncommitted edits to tracked files; there are no untracked files). Line numbers are for `skills/devserve/scripts/devserve` unless the line names another file.

Verdict: **fixes_needed** (0 Critical, 2 Important, 7 Minor).

## Tests run by the reviewer

- `/usr/bin/python3` (3.9.6) `-m unittest discover -s skills/devserve/scripts`: Ran 57, OK (skipped=26).
- `python3.14 -m unittest discover`: Ran 57, OK (skipped=25).
- `DEVSERVE_INTEGRATION=1 /usr/bin/python3 -m unittest discover` (scratch `tmux -L devserve-test-<pid>`, `devserve_test_<pid>*` databases on localhost:5432): ran twice, Ran 57 in about 43 s, OK (skipped=2). After the runs, 0 `devserve_test%` databases and no leftover devserve-test sockets were left.
- `ast.parse(..., feature_version=(3, 9))` on the script: OK. A grep for 3.10+ syntax (match, `X | Y` types, parenthesized context managers) found nothing.
- `python3.14 scripts/check.py`: `58 skills, always-on ~2385/2500 tokens, 0 errors`.
- I did not run TemplateBenchmark (`DEVSERVE_BENCH_SOURCE`), because it reads the dev database.

## Spec (sk-bso acceptance)

| Item | Holds? | Evidence |
|---|---|---|
| No systemd; tests pass on macOS and Linux against a scratch tmux | macOS yes; Linux not run | The only systemd text is the refusal hint at :274 and its test. No Linux run. |
| `up` in a ReportSystem worktree -> window, port, own DB; `ls` running; `down --drop-db` removes all | Stub app only | test_integration.py:194. The builder was not allowed to run a live ReportSystem server. The app also needs PR #352 to honour PORT (config/runtime.exs:97 sets PORT for prod only). |
| Secrets not in tmux env, argv, state file, `ls --json` | yes | Secrets stay in launcher memory (:851, :856). The pane argv is `_launch <dir> <unit>` (:946). `public()` is at :477. The test is at test_integration.py:210-221, with a positive control at :257. |
| template much faster than copy; refuses while base has connections | yes (times are in the report, not re-run) | :696-702; test_integration.py:482. |
| Killing tmux marks stopped; gc finds and drops DBs | yes | :451-457, :998-1007; test_integration.py:266. |
| Board and preview-cleanup work unchanged | yes on this Mac | `unit` format is kept (:389). Foreman `valid?/1` (foreman lib/foreman/previews/devserve.ex:41) checks unit, worktree, state, missing and url. These are all kept, and `main_units` is not validated there. On Linux, see I2. |
| configuration.md / lifecycle.md describe tmux; check.py passes | yes (py3.11+) | check.py imports tomllib, so it needs py3.11+. That is a pre-existing gate requirement. |

The optional Caddy URL item is not built. This is acceptable because it is optional and not in the acceptance list. The builder explained the reason correctly: foreman's `safe_url?` accepts only host 127.0.0.1. The ticket can record this as deferred.

## Important

### I1. `up` holds the global `devserve.lock` for the whole startup wait, which can be up to 75 minutes for ReportSystem
`devserve:1071-1073` takes `devserve.lock` around `tool.up()`, and `up` waits at `:949` with `timeout=5 * app['timeout'] + 30`. With the proposed `timeout = 900`, that is 4530 s. The old systemd code also held the lock while it waited (old :478). But the old default timeout was 120 s, and a ReportSystem first compile now makes long waits normal.
Failure scenario: build session A runs `devserve up` in a fresh ReportSystem worktree, and `mix ecto.migrate` compiles for 6 minutes. During those 6 minutes:
- build session B's `devserve up` blocks.
- `devserve down <A's unit>` from another terminal blocks, so nobody can cancel the starting preview except A's own Ctrl-C.
- `gc` blocks.
- Every foreman board Start or Stop action blocks too. These run under `timeout 180` (devserve.ex:63), so they fail with "devserve exited 124".

Parallel build sessions thus run one at a time and the board appears broken. Suggested fix: hold `devserve.lock` only for the port choice, the registry `put` and the tmux launch. Then release it and wait without the lock. `down` already coordinates with the launcher through the state file and SIGTERM.

### I2. Merging this change breaks every devserve command on the Linux host until someone edits its config, and existing systemd previews become invisible
`load_config` refuses any `*.service` `main_units` entry (`:270-275`). The Linux foreman entry has `main_units = ["foreman-web.service", ...]` (report, Risk 1), so `devserve ls --json` exits 1 there. Foreman's Previews panel then shows an error, and `preview-cleanup.py` fails for every session. In addition, previews started by the old systemd backend are not in the new `previews.json`. Their units keep running, and `gc` (`:998`), which reads only the state file, never finds or drops their `devserve:v1:` databases.
Failure scenario: the user pulls the merged skills repo on Linux. The next dispatch close-out runs `preview-cleanup.py`, which fails. The old preview units and their databases stay until someone removes them by hand.
Suggested fix: warn about and skip `.service` entries, or list them as `inactive`, instead of raising. Add a one-time note, or a `gc` path, for databases with a `devserve:v1:` comment and no state entry (`SELECT datname FROM pg_database WHERE shobj_description(oid,'pg_database') LIKE 'devserve:v1:%'`). If the decision is to keep the hard error, the ticket must have the Linux config edit as a merge step that the coordinator owns, not only a line in the report.

## Minor

### M1. A cancel during CREATE DATABASE can leave a database without its comment, which blocks that worktree permanently
`prepare` (`:729-734`) runs `CREATE DATABASE` and then, as a separate statement, `COMMENT ON DATABASE`. A SIGTERM (from `down`, or from a Ctrl-C in `up` at `:950-952`) while the template clone runs raises `StartupCancelled` inside `run()`. `run()` then kills psql (`:489-491`), but the server backend still completes the CREATE. The comment is never set. After that, `database_status` (`:682-683`) raises "refusing database not created by devserve" on every `up` and `down --drop-db` for that worktree, and only a manual DROP fixes it. The window is about 5 s for a FILE_COPY of the 8.7 GB DB (0.4 s with clone).
Fix: run CREATE and COMMENT with `signals_blocked()`, or do the CREATE and COMMENT in one psql session that the launcher does not interrupt.

### M2. Running `up` again while a preview is `starting` fails with an internal error message
`TRANSITIONS` (`:427-441`) has no `('starting', 'up')` entry, so `step` raises `invalid lifecycle event: starting/up` (`:448`, called from `:931`). This happens, for example, after foreman's `timeout 180` killed the first `up` during the ReportSystem compile, when an agent or the board retries. A clearer result is to wait for the existing launcher (or print "already starting; see devserve logs <unit>").

### M3. Migrate and seed output is discarded, so a failed first compile gives no diagnosis
`prepare` uses `run()` (`:739`, `:741`). `run()` captures stdout and drops stderr, and its error is only `mix failed (exit 1)` (`:494`). For ReportSystem, `mix ecto.migrate` is where the first compile happens: the pane and log show nothing for minutes, and a compile error leaves only the exit status. This is pre-existing (old :234), but it now matters more. Suggested fix: stream the migrate and seed output to `Output`, as the launcher does for `start`. These are the app's own tools, so they are not the database-tool credential leak that `run()` guards against.

### M4. `refresh_base` can leave no base when the rename fails after the DROP
`:782-791`: after `DROP DATABASE base` succeeds, a failed `RENAME` leads to the except branch, which drops the staging copy too. The result is no base, and every template `up` fails until someone runs a new refresh. No data is lost, because the base can be rebuilt. Suggested fix: rename the old base aside first, or skip the staging drop once the base is gone.

### M5. One bad row stops the whole `gc`
`gc` (`:998-1007`) calls `down(row, True)` without catching per-row errors. `down` calls `secret_env(row['config'])` (`:993`). Suppose an env_file was changed back to mode 0644: the CLI refuses it at `:290`, then every later `gc` stops at that row. Every preview after that row then never gets cleaned up. Suggested fix: catch per-row errors, report them, and continue.

### M6. The preview inherits the tmux server's global environment
The launcher builds the app environment from its own `os.environ` (`:361`), which is the tmux server's global environment. If devserve starts the server, that environment comes from the caller (for example the foreman launchd agent with `FOREMAN_SESSION` set, `:617-622`). All later user shells on that server then inherit `FOREMAN_SESSION`. Variables such as `DATABASE_READONLY_URL` (ReportSystem config/runtime.exs:107) also reach previews when they are in that environment. The report documents this, but nothing in the code limits it. Suggested fix: start a missing server with `-f /dev/null` and a minimal `env -i`-style environment, or set only `PATH` and `HOME` from the app `env`.

### M7. Style nits
There are leftover triple blank lines where the old banner comments were (`:196-197`, `:383`, `:480`, `:525`, `:606`, `:659`). Also, `refresh_base --dump` has a hard 3600 s ceiling (`:781`), so a source larger than about 8 GB on slower disks fails with "pg_restore failed".

## Risk axis: cleared

- **Database drops**: `drop_database` (`:687-689`) requires both `names(app, worktree) == (unit, database)` and the comment `devserve:v1:<unit>:<sha256(worktree)>` (`:677-684`). `Registry.read` (`:566-569`) validates the same name identity for every entry, so a changed state file cannot point a drop at another name. `refresh_base` drops the base and `<base>_next` only when their comment is the `devserve:base:v1:<app>` mark (`:761-768`, `:789`). A base that exists without a comment returns `''`, not `None`, so it is refused (`:762`). Config refuses `template_database == source_database` (`:244`), and database names are regex-checked before they go into SQL (`:242`). I found no path that drops a database devserve did not create.
- **Secrets**: env_file values stay in the CLI's or launcher's local variables and go into child environments only (`:332-357`, `:661-663`, `:855-857`). `run()` errors name only the executable (`:494`), env_file parse errors give only line numbers (`:301-327`), and the state file stores `config` (with the env_file path, not its values) plus the public fields. `env` refuses KEY, TOKEN, SECRET and PASSWORD names (`:259`). The integration test checks every place the acceptance item names.
- **tmux kills**: `Tmux.windows()` lists only `=devserve` (`:626`). `kill` requires the window id, the name and the server pid to match (`:647-651`). SIGTERM goes only to a pane pid that `window_alive` confirmed (`:460-464`, `:979-981`). After a server restart the server pid differs, so a reused `@N` id is not killed. The test sockets are private (`-L devserve-test-<pid>`).
- **State-file races**: every read-modify-write is under `state.lock`, with signals blocked (`:550-556`, `:584-604`). Writes are atomic with tmp + fsync + replace (`:572-582`). `update` refuses a removed unit, so a late launcher cannot bring back a deleted entry (`:593-594`). Readers without the lock see whole files.
- **Python 3.9**: the TOML subset parser replaces tomllib. `str.removesuffix` needs 3.9 and is available. Tests pass on 3.9.6.

## Standards

The code style matches the repo: stdlib only, single quotes, compact functions, and the declared `TRANSITIONS` table with `step()`, as the house state-machine rule requires. The tests are meaningful. They test behaviour through the CLI with real tmux and Postgres: secret boundaries with a positive control, rollback, collisions, the format-injection path and consumer contracts. The unit tests cover the parser's parity with tomllib, env_file refusals, registry concurrency and tampering. There are no tests for I1 (concurrent `up`/`down` while a preview starts) or M1.
