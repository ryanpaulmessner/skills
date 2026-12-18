# Configuration and app contract

Config lives at `~/.config/devserve/apps.toml`. `DEVSERVE_CONFIG_DIR` overrides its directory for tests.
Creating user config or changing an app's dev config requires operator approval.

```toml
[[apps]]
name = "example"
path = "~/dev/example"
ports = [4700, 4799]
start = ["/absolute/path/to/mix", "phx.server"]
env_file = "~/.local/share/devserve/pg.env"
env = { APP_ROLE = "web" }
data = "copy"
source_database = "example_dev"
migrate = ["/absolute/path/to/mix", "ecto.migrate"]
main_units = ["example-web.service"]
```

`name`, `path`, `ports`, `start`, `data`, and `migrate` are required. Names are lowercase identifiers
(up to 20 characters, letters/digits/underscores). Commands are nonempty argv arrays, not shell strings;
use absolute executables or configure a non-secret PATH in `env` (services do not source shell profiles).
`path` and `env_file` accept absolute paths or a leading `~` or `$HOME` (alone or followed by `/`).
At load time devserve expands that first component once to the current user's home, then requires an
absolute path. It does not expand `~user`, other variables, or anything in `start`, `migrate`, `seed` or `env`.
App port ranges are inclusive, 1024–65535, and must not overlap.
Worktrees match by Git common directory, not branch or basename. Set `path` to the app folder in the main checkout.
`up` maps that folder into the target worktree. With one app, run it from anywhere in the worktree.
With several, the closest enclosing app wins. Outside all of them, `up` lists the folders to choose from.
The mapped app folder is the working directory and the `worktree` path used for preview identity.

`data = "copy"` requires `source_database`, a PostgreSQL database name, never a credential-bearing URL.
`data = "fresh"` requires `seed`, an argv array: create → migrate → seed. Copy uses
`pg_dump --format=custom` → `pg_restore --no-owner --no-acl` → migrate. A kept database is reused,
with migrations rerun but no recopy or reseed. To recopy, use `down --drop-db`, then `up`.
`env_file`, `env`, `env_file_export`, `extra_ports`, `timeout`, and `main_units` are optional. Unknown fields are errors.

- `timeout`: integer from 10 to 3600 seconds (default `120`). Bounds each preparation step (database creation, copy, migrate, seed) and the wait for the localhost TCP listener.
- `extra_ports`: up to 8 distinct environment variable names (`[A-Z_][A-Z0-9_]*`), excluding `PORT`, `DATABASE_URL`, `PREVIEW`, `NOTIFY_SOCKET`, `DEVSERVE_*`, and keys already in `env`. A preview claims `1 + len(extra_ports)` consecutive free ports in the app range so two previews never overlap; each variable receives `PORT` plus its 1-based position.
- `env_file_export`: boolean (default `true`). When `true`, every value in `env_file` is exported to the app, migrate, and seed, and values using shell substitution (`$` or `` ` `` outside single quotes) are refused, naming the key without its value. When `false`, `env_file` values are not exported so the app loads its own env file, while database tools still receive `PG*` values (or credentials parsed from a literal `DATABASE_URL`).
- `main_units`: list of read-only main service probes: `tcp:<port>` (1024–65535, active when something listens on `127.0.0.1:<port>`), `tmux:<target>` (active when the pane exists and is alive), or `<name>.service` (systemd unit, Linux only). `tcp:` and `tmux:` units are reported by `ls` on every platform.

`data = "template"` requires `template_database`, a database name up to 58 characters.
Run `base refresh <app>` to clone `source_database` into an owned base, then clone that base for each preview.
The source must have no connections during refresh; `--dump` uses pg_dump/pg_restore instead and allows a busy source.
Refresh builds a staging database and swaps names transactionally. It refuses unowned base/staging databases.
Preview migrations still run on every start. Base databases are retained by gc and down.
Templates and orphan cleanup are shared by both backends; existing copy/fresh preparation is unchanged.

## Secret transport

All config, command arrays, branch names, owner labels, and worktree paths are public metadata.
Put secrets only in the untracked `env_file` (chmod 600), using systemd EnvironmentFile syntax, not shell exports.
It may contain `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, and application secrets. PostgreSQL defaults are
localhost:5432 and the OS username. Use TCP authentication; Unix-socket DATABASE_URL generation is not supported.
On Linux/systemd, EnvironmentFile is loaded by systemd, not parsed or copied into CLI arguments.
On tmux, the worker reads a literal dotenv subset: `KEY=value`, optional `export`, blank lines and full-line comments.
Matching single/double quotes are removed. Use single quotes for literal dollar signs; shell substitution and
backslash escapes are rejected otherwise. The file must be owned by you with mode 0600.
Its values never enter the state file, tmux command arguments, or tmux server environment.
Reserve `DEVSERVE_*` and `NOTIFY_SOCKET` for the tool. `PORT`, `DATABASE_URL`, and `PREVIEW` are overridden for the app.

The worker builds DATABASE_URL in memory; database tools receive authentication via their environment.
The unit's `Environment` contains only non-secret metadata, PORT, PREVIEW, and plain `env` variables.
The EnvironmentFile path is visible in `systemctl show`; its values are not. Applications and configured
commands must not print secrets or put DATABASE_URL in subprocess argv. The tool cannot make an
arbitrary application's logging safe. On failure, `up` names the step (create database, migrate, seed or start)
and shows its output (last 100 lines for start). The worker replaces literal `DATABASE_URL`, PostgreSQL password
and `env_file` values with `***` in diagnostics and app logs. Do not rely on this to catch transformed secrets.

## App contract

Start and migration/seed commands receive `PORT`, `DATABASE_URL`, `PREVIEW=1`, and any configured `extra_ports`.
The dev server must bind on the assigned port and honor DATABASE_URL. Up waits for a localhost TCP listener
(up to `timeout` seconds, default 120, after preparation); browser/content checks remain the caller's responsibility.
With `PREVIEW=1`, a preview never writes, spends or acts outside itself without a user click.
Outside reads (assets, GET requests to public APIs) are allowed. Check boot, watchers, scheduled jobs
and pending actions in copied data before registering an app.

## Add a Phoenix app

1. In `config/runtime.exs`, add only missing overrides. Keep normal defaults when variables are absent:

   ```elixir
   if config_env() == :dev do
     if port = System.get_env("PORT") do
       config :example, ExampleWeb.Endpoint, http: [port: String.to_integer(port)]
     end

     if url = System.get_env("DATABASE_URL") do
       config :example, Example.Repo, url: url, show_sensitive_data_on_connection_error: false
     end
   end
   ```

2. From the worktree directory containing `mix.exs`, fetch dependencies and prepare assets with the app's
   commands (skip aliases that touch the normal database). Check Repo SSL against local PostgreSQL
   and compile once with the tool versions the service will use. On Linux, compare `mix --version` with
   `systemd-run --user --wait --pipe --collect --working-directory="$PWD" /usr/bin/env mix --version`.
   If they match, use `"mix"` in all command arrays, not a `~/` shim path.
3. `export DEVSERVE_CONFIG_DIR=$(mktemp -d)`. If `~/.config/devserve/apps.toml` exists, copy it into
   that directory first so `devserve ls` checks the new range against all installed ranges. Append an
   adapted `[[apps]]` block from the example to `$DEVSERVE_CONFIG_DIR/apps.toml`.
   Set the main checkout `path` (e.g. `~/dev/example`), unique name, free range and an untracked TCP
   login `env_file` (e.g. `~/.local/share/devserve/pg.env`). Omit unused `env` and absent main units.
   Unless the preview needs existing data, replace `source_database` with
   `seed = ["mix", "run", "priv/repo/seeds.exs"]` and set `data = "fresh"`; use `seed = ["/usr/bin/true"]`
   if there are no seeds.
4. Run `devserve ls` (it validates registrations but lists services), then `devserve up` from the worktree.
   Open the URL and match worktree, owner, port, unit and database in `devserve ls --json`.
   On the preview cluster, check `SELECT count(*) FROM pg_database WHERE datname = '<database>';`
   with a local `psql -d postgres` login before and after `devserve down <unit> --drop-db`. Expect 1 then 0;
   confirm the unit disappeared from `devserve ls --json`. Unset `DEVSERVE_CONFIG_DIR` and hand off
   only the new entry with portable `~/` paths.

## Registry and cleanup

Unit names use `devserve-<app>-<sanitized-worktree>-<path-hash>.service`; databases use
`<app>_preview_<sanitized-worktree>_<path-hash>`. The path hash distinguishes same-basename worktrees.
`ls --json` previews contain `unit`, `app`, `worktree`, `branch`, `port`, `url`, `database`, `owner`,
`state`, and `missing`. Tmux entries also carry `backend = "tmux"`; older/systemd entries omit it.
Main entries contain `unit`, `app`, and systemd `state`. Systemd main units are Linux-only and read-only.

On Linux, systemd remains the default registry. RemainAfterExit retains a stopped preview as an `active/exited` unit;
its StatusText is the logical lifecycle state. `down --drop-db` drops the owned database before unloading
the unit. If dropping fails, metadata stays available for retry. Mutation commands serialize on a runtime
flock (a lock, not a registry file). Other programs can still race a port bind; startup failure rolls back
new data. Commands time out after 120 seconds; total startup waiting is bounded at 150 seconds.
Ctrl-C during startup stops the worker and rolls back new data.

On macOS, previews run in windows of the `devserve` tmux session. The private registry is
`$XDG_STATE_HOME/devserve/previews.json`, defaulting to `~/.local/state/devserve/previews.json`.
`DEVSERVE_STATE_DIR` overrides that directory. Writes use flock and atomic replacement in the versioned format
`{"version": 1, "previews": {...}}`; old flat files remain readable, and unknown entries are preserved untouched.
Keep the directory mode 0700. Logs live under `logs/` in the same directory, mode 0600, and `logs -f` follows them.
`down --drop-db` removes the entry and log only after a successful database drop. Window name, server PID,
pane PID, pane ID, and an ownership token must match before a window is stopped or removed; entries lacking a
house ownership token/pane ID (such as those created by an older installed command) are listed by `ls` but
refused by `down` and `gc`. Unrelated windows and the session itself are never removed.
`DEVSERVE_TMUX_SOCKET` selects a named socket or absolute socket path for isolated tests. Keep a distinct state
directory per socket; a socket mismatch fails closed. The caller's `$TMUX` does not redirect previews.

Linux commands read both registries, regardless of the selected backend. `up` reuses an existing preview's
backend; `down`, `logs`, and `gc` route to its owner. Duplicate identities across registries fail closed.
On macOS no systemd queries run. Mutations serialize across backends on the same host.

Units vanish on reboot; databases kept by `down` do not. Re-running `up` at the same path reclaims an owned
database. `gc` also discovers orphan databases by exact name and ownership comment, checks all known previews,
and retains those belonging to existing git worktrees. `gc --stopped` also removes stopped/failed previews and
orphans for existing worktrees. An orphan with active connections is never dropped. Source and base databases
are excluded. Orphan discovery uses each configured app's PostgreSQL credentials and git worktree list.
An interrupted CREATE DATABASE before its ownership COMMENT may leave an unmarked database; the tool refuses
to adopt or delete it. Inspect it manually rather than weakening the ownership check.
