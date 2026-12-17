# sk-bso: devserve tmux backend (build report)

Worktree `/Users/ryanmessner/dev/foreman-worktrees/devserve-tmux`, branch `feat/devserve-tmux`, base 8136134.
Nothing is committed. The R1 update below supersedes the original report's line numbers, test counts and Linux config-break finding.

## R1 fixes and verification

Implemented I1, I2, M1–M3 and optional M4–M5. M6/M7 were excluded as requested.

- **I1:** `up` releases `devserve.lock` after port allocation, registry write and tmux launch; `await_up` waits unlocked (`scripts/devserve:1015,1183`). The slow-migration regression starts another worktree and stops the first preview before migration completes (`test_integration.py:403`).
- **I2:** legacy `*.service` main units warn and are skipped instead of invalidating config (:278). Warnings are suppressed for `ls --json` because foreman merges stderr into stdout. GC discovers databases absent from state using matching ownership comments and database names, then matches worktree path hashes against git's worktree list (:722,1093). Tests cover removed/live worktrees, forged comments and consumer-safe listing (:458,480). Old systemd processes still require manual stopping.
- **M1:** CREATE and ownership COMMENT run with stop signals blocked (:788). Catchable cancellation cannot split them. SIGKILL, machine failure or a failed COMMENT can still leave an unmarked database requiring manual inspection; ownership checks are not weakened.
- **M2:** `starting/up` is a no-effect transition; repeated up waits for the same preview. Interrupting a second waiter does not stop the first caller's preview (:438,1015; test :420).
- **M3:** migration and seed stdout/stderr stream into the preview log (:510,780). Failing-migration output and exit status are tested (:429). App commands must not print secrets; database-tool diagnostics remain suppressed.
- **M4:** template refresh swaps names in one PostgreSQL transaction, retaining the old base until the new name is installed (:850). A scratch-database probe confirmed transactional rename support; the template test checks no retired database remains after refresh (:618).
- **M5:** GC reports a failed row and continues with other rows, then exits nonzero (:1069; test :438).

### Standards

Sequential self-review of the revised working-tree diff against 8136134: no new blocking findings. Lifecycle transitions remain centralized; lifecycle.md was regenerated. Python 3.9 compatibility and stdlib-only implementation are retained.

### Spec

Required R1 items have regression coverage. Mutation checks caught restoring the long-held lock, removing the starting/up transition, removing the CREATE/COMMENT signal mask, disabling orphan discovery and suppressing migration logs. These mutations were restored before final verification. Linux execution and live ReportSystem acceptance remain outside this run; optional Caddy remains deferred.

### Risk

Orphan deletion requires a matching app/name/unit/hash identity and rechecks ownership before dropping. Forged identities are ignored. Legacy systemd processes are not stopped by this backend; stop them before orphan cleanup. A broken row no longer prevents unrelated registry rows from being cleaned. Errors during orphan scanning are handled per app, not per orphan. Migration/seed logs intentionally contain application output, so those commands must avoid printing credentials.

No new blocking findings in the R1 self-review. Outstanding broader acceptance limits remain below.

### Fresh verification

```
DEVSERVE_INTEGRATION=1 /usr/bin/python3 -m unittest discover -s skills/devserve/scripts
Ran 66 tests in 60.358s
OK (skipped=2)
/opt/homebrew/bin/python3.14 scripts/check.py
58 skills, always-on ~2385/2500 tokens, 0 errors
git diff --check
(no output; exit 0)
```

Earlier final-artifact runs in this correction cycle: Python 3.9 integration passed twice (59.176s, 62.336s), Python 3.14 integration passed (59.730s, one skipped). Unit discovery passed on both versions. Python 3.9 syntax parsing passed. Benchmark was not rerun. No commits, ticket edits, user config changes or real ReportSystem launches. The untracked `.pi/bifrost-state.json` was left untouched.

## Original build report (historical)

The following records the initial build, before the R1 corrections above.

## Summary

devserve no longer uses systemd. Each preview runs in a window of a `devserve` tmux session (default server, or
`tmux_socket` / `DEVSERVE_TMUX_SOCKET`). A launcher inside the pane prepares the database, runs `start`, and
writes the state to a JSON state file. The CLI interface, the unit id format and the `ls --json` fields are
unchanged. `preview-cleanup.py` passes against the new listing without changes.

New: `data = "template"` with `devserve base refresh <app> [--dump]`, `extra_ports` (ReportSystem's HTTPS_PORT),
`env_file_export`, `timeout`, `main_units = ["tcp:<port>" | "tmux:<target>"]`, and `gc --stopped`.
The script runs on Python 3.9 (`/usr/bin/python3` here), using its own TOML subset parser instead of tomllib.

The 8.7 GB-class benchmark of `report_system_dev`: copy (pg_dump+pg_restore) took **429.1 s**, a template clone
**0.4 s**, and a plain FILE_COPY template 5.5 s.

## What changed (file:line)

`skills/devserve/scripts/devserve` (rewritten, 1076 lines):
- `_Toml` / `parse_toml` :33. Strict TOML subset (strings, ints, bools, multi-line arrays, inline tables,
  `[[apps]]`). It errors with a line number on anything else. Parity with tomllib is tested on 3.14.
- `load_config` :202. Adds `data = template` + `template_database` (≤58 chars) and `timeout`. Adds `extra_ports`
  and `env_file_export`. Adds the top-level `tmux_socket`. `main_units` accept `tcp:<port>` / `tmux:<target>`;
  `*.service` is refused with the replacement named (:273).
- `read_env_file` :287. Dotenv subset; it refuses a file that is not owned by the user with mode 0600. Values with
  `$` or backticks are marked dynamic. Errors give line numbers, never values.
- `secret_env` :332. Gives (tool env, exported). PG* comes from the file, or from its literal DATABASE_URL.
  Exporting dynamic values is refused.
- `app_environment` :360. Sets DATABASE_URL (no empty password), PORT, PREVIEW=1 and the extra port vars, and
  strips DEVSERVE_*.
- `choose_port` :411. A block of `1 + len(extra_ports)` ports; each must bind on `::` and `0.0.0.0` and have no
  listener.
- `observed_state` :451 and `window_alive` :460. Liveness = window id + name + server pid + pane pid alive (+
  TCP listener for `running`).
- `Registry` :534. `previews.json` in `$XDG_STATE_HOME/devserve` (0700/0600), written atomically under
  `state.lock` with signals blocked. It refuses a non-private directory (:541). Logs go to `logs/<window>.log`.
- `Tmux` :608. Strips the caller's `$TMUX` so the default server is used (:617). `launch` :635 creates the
  window via argv, without `-c` and without a shell, and sets `remain-on-exit`. `kill` :647 requires id, name and
  server pid to match.
- `create_from_template` / `clone_database` :696. Refuses while the base has connections, and uses
  `file_copy_method = clone` on PG18. `refresh_base` :749 clones the source (refuses while it has connections) or
  uses `--dump`, then swaps `<base>_next` in and sets ALLOW_CONNECTIONS false.
- `launcher` :822. Runs in the pane. Handles SIGTERM/SIGHUP/SIGINT (:837). All state changes go through
  `step()`. The app's output is copied to the pane and the log, and the app's stdin is a pipe that stays open.
- `Devserve.up/stop/down/gc/mains/logs` :920–1018. The pane argv is only `python devserve _launch <state-dir>
  <unit>` (:946).

Other files:
- `scripts/test_devserve.py`: 57 tests including the new TOML, env_file, registry (concurrency, perms, tamper),
  liveness, tmux env and port-block tests.
- `scripts/test_integration.py`: 26 opt-in tests against a scratch tmux server and Postgres (list at :194–566).
  `DEVSERVE_TEST_PGPORT` points them at a scratch cluster. `TemplateBenchmark` :574 runs only when
  `DEVSERVE_BENCH_SOURCE` is set.
- `scripts/render_lifecycle.py` and `lifecycle.md`: an added table of how recorded states are observed.
- `SKILL.md` and `configuration.md`: rewritten for tmux, the state file, template mode, the secret rules and the
  new fields.

## Acceptance evidence

| Acceptance item | Status | Evidence |
|---|---|---|
| No systemd/systemctl; tests pass on macOS (and Linux) against a scratch tmux server | **macOS yes; Linux not run** | `grep -i systemd\|systemctl\|journalctl` finds only the refusal hint (:273) and its test. The suites pass on py3.9 and py3.14 (output below). No Linux host was available. The code uses no /proc or /sys. |
| `up` in a ReportSystem worktree starts its server in a tmux window on the assigned port with its own DB; `ls` running; `down --drop-db` removes window, state, DB | **Stub app yes; ReportSystem not run live** (the brief forbids starting a real ReportSystem server) | `test_copied_preview_lifecycle_and_secret_boundary` :194 checks the window name, `running`, separate ports and DBs, and that down / `--drop-db` remove the window, entry and DB. The ReportSystem entry below loads, and `ls --json` with it reports `tcp:5100 active`. |
| Secrets not in `tmux show-environment`, pane argv, state file, `ls --json` | yes | :210–221 checks the canary across the pane process tree (`ps`), `show-environment -g` and `-t devserve`, `previews.json` and `ls --json`. The positive control :257 proves the argv check detects a canary. |
| `template` much faster than `copy` (record both times); refuses while base has connections | yes | Bench on `report_system_dev`: copy 429.1 s vs clone 0.4 s (file_copy 5.5 s). Refusal: :482 (`has 1 connection`, for both `up` and refresh). |
| Killing the tmux server marks previews stopped/missing; `gc` finds and can drop their DBs | yes | :266. The app pid is gone after `kill-server`, `ls` says `stopped`, `gc` lists the DB, and `gc --stopped` drops it. :283: after SIGKILL of the launcher, `ls` says `stopped`. |
| Foreman board and `preview-cleanup.py` work unchanged | cleanup yes; board by contract | :237 checks the rows against a transcription of `Foreman.Previews.Devserve.valid?/1` (unit regex, states, `missing` bool, `http://127.0.0.1:<port>`), then runs the real `skills/dispatch/scripts/preview-cleanup.py stub-session`, which exits 0 and leaves no rows or DBs. The foreman app itself was not run. |
| configuration.md and lifecycle.md describe tmux; `check.py` passes | yes (on py3.11+) | `python3.14 scripts/check.py`: `58 skills, always-on ~2385/2500 tokens, 0 errors`. On `/usr/bin/python3` (3.9), check.py itself fails to import `tomllib`; that is a pre-existing gate requirement, not from this diff. |

TDD: the unit suite was red at import on 3.9 (`tomllib`), and the integration suite was red against the old
script (21 failures, 1 error). New tests were red before their code: `--dump`/connection refusal and the
unrestorable-data fidelity test, the `Tmux.environment` test, and the private-directory test. Mutation checks
were caught by tests: SIGHUP handler removed, running-without-listener kept as running, env_file exported despite
`env_file_export = false`, private-dir check removed.

## Review (code-review on own diff vs 8136134; axes run one after another)

### Standards (AGENTS.md, standards baseline, house state-machine rule)
- Important, fixed: the launcher set `state = 'failed'` directly when env_file failed before `up`, bypassing
  `step()`. Reading env_file is now part of the `prepare` effect, so failures go starting → error → failed.
  `up` records `step(initial, 'up')`'s target rather than the literal `'starting'`.
- Minor, fixed: section banner comments, unused `windows` parameters, the magic `58` (now `STAGING_SUFFIX`).
- Remaining comments explain external constraints only (tmux `$TMUX`, PG18 clone, suppressed child stderr).

### Spec (sk-bso)
- Missing, open: **optional Caddy URLs not implemented.** `url` must stay `http://127.0.0.1:<port>`, because
  foreman's `safe_url?` rejects any other host and would mark the whole registry invalid. A readable URL needs a
  new field plus a foreman change. This needs a decision.
- Partial, open: live ReportSystem `up` (forbidden here; also needs PR #352 merged, see below) and a Linux run.
- Scope additions, all needed: `extra_ports` (HTTPS_PORT), `env_file_export` (ReportSystem's `.env` uses
  `$(cat …)`), `timeout` (first compile), the TOML subset (Python 3.9), `base refresh --dump`, and `gc --stopped`.
- Wrong, fixed during build: refresh by dump/restore **fails on `report_system_dev`**. pg_restore aborts
  re-adding FK `zoho_raw_accounts_sync_job_id_fkey`, because the data violates it (rows loaded with triggers
  off). Refresh now clones the source by default (faithful, seconds) and keeps `--dump` as an option. The same
  data means `data = "copy"` cannot work for ReportSystem; use `template`.

### Risk (dropping databases, secrets, killing tmux windows)
- **Safety fact:** every destructive action is gated on recorded identity.
  - DB drop requires the comment `devserve:v1:<unit>:<sha256(worktree)>` and `names(app, worktree) == (unit,
    database)` (`database_status` :677).
  - Window kill requires matching window id, name and server pid (:647).
  - SIGTERM goes only to a pane pid that `window_alive` confirms.
  - Proof level 4: `test_unowned_collision…` :359, `test_rollback_refusal…` :321, and the throwaway
    `/tmp/devserve-risk/proof.py`, which printed `PROOF 1 ok: kill requires id+name+server; same-named window in
    another session untouched`.
- Confirmed risks:
  1. Linux: the existing foreman entry's `main_units = ["foreman-web.service", …]` is now refused, so every
     command fails until the entry changes to `["tcp:4747"]` (operator-approved config edit; do it with the
     merge).
  2. foreman runs `devserve up` under `timeout 180`. ReportSystem's first `mix` compile in a fresh worktree can
     exceed that. The board then shows an error while the preview finishes starting.
  3. A SIGKILLed launcher leaves the app running (own process group); `ls` shows `stopped`. This is documented.
  4. When devserve starts the default tmux server itself, that server inherits the caller's environment
     (devserve never puts env_file values there). This is documented.
  5. The shared Postgres (max_connections 100) was saturated by other sessions' `report_system_test_*` runs during
     the build. The integration suite then fails with `psql failed (exit 2)` and its cleanup cannot drop
     databases. I dropped 12 leftover `devserve_test_*` databases afterwards; `devserve_test%` count is now 0.
- Cleared:
  - `ls --json` keeps exactly the 10 public keys (`public()`, :221).
  - Worktree paths with `%h #{pane_id} #(touch pwned)` are not format-expanded (:388).
  - Per-test tmux sockets and scratch DBs are cleaned up.
  - The state file survives concurrent writers (8 processes × 20 updates, unit test).

Findings per axis: Standards 1 Important (fixed), 3 Minor (fixed). Spec: Caddy not done (decision), live
ReportSystem and Linux not run, refresh-by-dump wrong for ReportSystem (fixed). Risk: worst is the Linux config
break on merge.

## ReportSystem registration (for `~/.config/devserve/apps.toml`; not created)

```toml
[[apps]]
name = "report_system"
path = "/Users/ryanmessner/dev/work/ReportSystem"
ports = [5110, 5199]
extra_ports = ["HTTPS_PORT"]
start = ["/Users/ryanmessner/.asdf/shims/mix", "phx.server"]
migrate = ["/Users/ryanmessner/.asdf/shims/mix", "ecto.migrate"]
env_file = "/Users/ryanmessner/dev/work/ReportSystem/.env"
env_file_export = false
env = { MIX_ENV = "dev", LANG = "en_US.UTF-8", PATH = "/Users/ryanmessner/.asdf/shims:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin" }
data = "template"
template_database = "report_system_preview_base"
source_database = "report_system_dev"
timeout = 900
main_units = ["tcp:5100"]
```

Checked: this file loads (`load_config`) and `ls --json` with it reports `{"app": "report_system", "state":
"active", "unit": "tcp:5100"}`. Parsing the 0600 copy of the same `.env` (in fix-branches/dev-ports) gives 20
keys. The 5 Google Ads keys are dynamic (`$(cat …)`), which is why `env_file_export = false`: the app loads its
own `.env` through Dotenvy, and devserve's variables win. Database tools take `root@localhost:5432` from its
DATABASE_URL. The preview's DATABASE_URL uses the same user with the preview database name.

One-time steps, all needing operator approval:
1. `chmod 600 /Users/ryanmessner/dev/work/ReportSystem/.env`. It is 0644 today and devserve refuses it.
2. `ln -s /Users/ryanmessner/dev/utils/skills/skills/devserve/scripts/devserve ~/.local/bin/devserve` after merge.
   foreman and `preview-cleanup.py` call `devserve` from PATH; it is not linked today.
3. Stop the main dev server for a few seconds, run `devserve base refresh report_system` (it clones
   `report_system_dev`, which has 14 connections while the server runs), then restart the server. Rerun the
   refresh whenever previews should see newer dev data.
4. Merge ReportSystem PR #352 (chore/per-worktree-ports) into the branches you preview. Without it the app
   ignores PORT/HTTPS_PORT, binds 5100 (taken by the main server), and the preview reads `failed`.

Command a build session runs (from its ReportSystem worktree):

```sh
FOREMAN_SESSION=<window> devserve up
# before the symlink exists:
FOREMAN_SESSION=<window> python3 /Users/ryanmessner/dev/utils/skills/skills/devserve/scripts/devserve up
```

## Open

- Decision: Caddy readable URLs (new `ls` field + foreman change, or drop the optional item).
- Decision: ReportSystem does not honour PREVIEW=1. A preview runs Oban crons and external API clients against
  its cloned DB with the dev credentials, the same as a second dev server started by hand. Should ReportSystem
  disable crons and external writes under PREVIEW=1?
- Linux run of both suites, and the Linux foreman entry's `main_units` update (risk 1).
- Live check: `devserve up` in a ReportSystem worktree after steps 1–4. Expect a first compile of minutes,
  within `timeout = 900`.
- The brief said this Mac has no newer Python. In fact `/opt/homebrew/bin/python3.14` exists but is not first on
  PATH. The script stays 3.9-compatible; `scripts/check.py` needs 3.11+.

## Final test output

```
$ /usr/bin/python3 -m unittest discover -s skills/devserve/scripts
Ran 57 tests in 0.103s
OK (skipped=26)
$ python3.14 -m unittest discover -s skills/devserve/scripts
Ran 57 tests in 0.098s
OK (skipped=25)
$ DEVSERVE_INTEGRATION=1 /usr/bin/python3 -m unittest discover -s skills/devserve/scripts   (shared localhost:5432)
Ran 57 tests in 43.426s
OK (skipped=2)
$ DEVSERVE_TEST_PGPORT=25439 DEVSERVE_INTEGRATION=1 python3.14 -m unittest discover -s skills/devserve/scripts   (scratch cluster)
Ran 57 tests in 41.734s
OK (skipped=1)
$ DEVSERVE_BENCH_SOURCE=report_system_dev python3 -m unittest -v test_integration.TemplateBenchmark
bench report_system_dev -> 7810 MB: copy (dump+restore) 429.1s, template clone 0.4s, template file_copy 5.5s
OK
$ python3.14 scripts/check.py
58 skills, always-on ~2385/2500 tokens, 0 errors
```

Before the final edits, the full suite ran 10 times on the scratch cluster (8× py3.9, 2× py3.14). Nine runs were
clean. The one failure was a unit-test flake: a port-choice test picked ports in the ephemeral range, where client
sockets can take them. The test ports now come from 20000–32000; every run since has passed.
