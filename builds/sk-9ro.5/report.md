# sk-9ro.5 — WGN verified; GW2 proposed only

Two systemd WGN preview cycles succeeded. No main app started, no Ask click in the preview, no deployment or dotfiles edits. No push. Keep GW2 out of the live config until its prerequisites below are met. The two pre-existing WGN suite failures are reproduced below; t75 accepted them as out of scope.

## Handoff

- `apps.toml` beside this report is the two-entry handoff, not installed. Land the WGN stanza only after the WGN config change. Provision `/home/rpmessner/.local/share/devserve/pg.env` outside git, mode 0600, with `PGHOST`, `PGUSER`, `PGPASSWORD` for local TCP auth and a login allowed to create/drop its own databases (optional `PGPORT`). No credentials in TOML. Scratch login file removed. Peer socket login alone does not work with devserve's TCP URL. User systemd PATH contains the mise shims. No app main units found.
- Both `fresh`: `pg_database` had no WGN or GW2 dev database to copy. WGN has no seed script so it uses `/usr/bin/true`; GW2 has a comment-only seeds file. `mix ecto.migrate` and `mix phx.server` run in the specified worktree directory, not relative to the registered path.
- Skills branch `feat/sk-9ro.5-register-apps`: `d7f974620503113c78f545a5efcc27f1bdf70d38` (two ticket copies as directed by t75, reconcile at close-out), `3c21683513dad459c89a75fceeb93dba87cc6908` (SKILL.md pointer and configuration.md recipe). No CLI changes. Pre-existing untracked `.pi/` untouched.
- WGN `feat/sk-9ro.5-devserve` at `/home/rpmessner/dev/games/wow-addons/wgn-devserve`: `3c15d33b3eee0a3b11930283ee892a94278bb300` only `we_go_next/config/runtime.exs`. Dev formerly pinned 4000; PORT was prod-only. DATABASE_URL already applied in every environment but forced SSL; `SHOW ssl` returned `off`. Dev now accepts PORT, keeping the prior default, and dev previews alone bind loopback and use non-TLS local Postgres. Keep the login local.

## Registration and lifecycle evidence

From a clean `export DEVSERVE_CONFIG_DIR=$(mktemp -d)` registered WGN on its own, then repeated with both entries (same as handoff except scratch env_file). Ran from `/home/rpmessner/dev/games/wow-addons/wgn-devserve/we_go_next`, not its parent. Recipe replay by this build, not an independent second reader. Corrected the recipe to include service tool versions/compile, SSL, asset preparation, the no-seeds case, nested Mix cwd, and what ls actually lists. `mix deps.get`, `mix assets.setup`, `mix assets.build`; use `MISE_ZIG_VERSION=0.15.2` for WGN (installed, no default; bare Zig shim failed compilation). No manual server.

```
FOREMAN_SESSION=skills-apps DEVSERVE_CONFIG_DIR=<scratch> devserve up
http://127.0.0.1:4120
devserve ls --json
{"main_units": [], "previews": [{"app": "we_go_next", "branch": "feat/sk-9ro.5-devserve", "database": "we_go_next_preview_we_go_next_e0a5cbd7d0d7", "missing": false, "owner": "skills-apps", "port": 4120, "state": "running", "unit": "devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service", "url": "http://127.0.0.1:4120", "worktree": "/home/rpmessner/dev/games/wow-addons/wgn-devserve/we_go_next"}]}
GET / → 200 OK, title WoW Raid Diagnostic Tool, No Encounter Documents
ss: LISTEN 127.0.0.1:4120
select count(*) from schema_migrations; → 71 (preview login; peer role lacked table SELECT)
devserve down devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service --drop-db
devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service removed
devserve ls --json
{"main_units": [], "previews": []}
systemctl --user show devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service -p LoadState
LoadState=not-found
select count(*) from pg_database where datname='we_go_next_preview_we_go_next_e0a5cbd7d0d7'; → 0
```

Chromium capture: evidence/preview.png (main checkout, git-ignored). t75 clarified `ls` lists previews and installed units, not registrations. Actual `load_config` via Python runpy on handoff TOML: `[('we_go_next', [4120, 4129]), ('gw2', [4130, 4139])]`. Plain `devserve ls` exit 0, no services. In a scratch copy moving GW2's first port to 4129: `devserve: overlapping ports: we_go_next and gw2` (exit 1).

## Outside actions

WGN source audit: `application.ex` starts local supervision, Repo, orphan recovery, import and FileWatcher. `QuestionRunner.recover_orphans` records interruption, not a provider retry. EncounterLive lists/watches the configured log directory; watcher/import reads files, persists into Repo and local document store (default under this checkout; do not point DOCUMENTS_ROOT at shared data). No client file writes or automatic API/LLM actions found on boot or watcher paths. The legacy default drive mount was absent. Warcraft Logs POST is an explicit Mix import task. Analysis Ask can launch Codex or POST to Anthropic on user action; left enabled per sk-q-31e65f5d4be9f933. Browser tooltip JS is a passive GET. Asset installers can download dependencies; prepared before preview. This is source review, not packet tracing.

## GW2 — not verified

`git -C ~/dev/games/gw2 rev-parse --verify HEAD` → `fatal: Needed a single revision`. No commit from which to create a worktree. No edits or app run. Proposed stanza in apps.toml:

```toml
[[apps]]
name = "gw2"
path = "/home/rpmessner/dev/games/gw2"
ports = [4130, 4139]
start = ["mix", "phx.server"]
env_file = "/home/rpmessner/.local/share/devserve/pg.env"
data = "fresh"
migrate = ["mix", "ecto.migrate"]
seed = ["mix", "run", "priv/repo/seeds.exs"]
```

`config/runtime.exs:23` already honors PORT. Before the prod branch at line 42 add:

```elixir
if config_env() == :dev do
  if url = System.get_env("DATABASE_URL") do
    config :gw2, Gw2.Repo, url: url
  end
end
```

Without this, migration and startup can hit `gw2_dev`. Owner must establish HEAD, decide on scheduled authenticated reads, apply config and verify lifecycle before activation.

`config/config.exs:27` Oban Cron `0 */6 * * *` runs SyncAccount every six hours. `config/runtime.exs` resolves `GW2_API_KEY` or `GW2_API_KEY_FILE` (has a user-file fallback even without explicit env). No key → cancel without retry. `Gw2.Sync.run` parallel GETs under `https://api.guildwars2.com/v2/`: `account`, `account/achievements`, `account/wallet`, `account/materials`, `account/legendaryarmory`; missing definitions via `currencies` and `items` by IDs. It caches `gw2_definitions`, inserts `account_snapshots`, logs snapshot ID/account name and enqueues RecomputeGold via Oban. The chain can additionally GET `account/bank`, `account/inventory`, `characters?ids=all`, `account/masteries`, `masteries?ids=all`, `account/mounts/types`, `mounts/types?ids=all`, `achievements`, `commerce/prices`, `account/wizardsvault/{daily,weekly,special}`, `account/worldbosses` and repeat account/item reads as needed. Recompute upserts `gold_facts` and broadcasts locally. All external requests found are reads (`Gw2.Api` uses Req.get); account data, caches, facts and jobs persist in the configured PostgreSQL Repo. No guard designed or credential accessed.

## Gates and baseline

Skills: `python3 -m unittest discover -s skills/devserve/scripts` → Ran 43 tests, OK (skipped=33); `python3 scripts/check.py` → 68 skills, always-on ~2468/2500 tokens, 0 errors. `docket check` in main → `{"valid":true,"errors":[]}`. Both diffs pass `git diff --check`.

WGN has no precommit alias. From `wgn-devserve/we_go_next`:

```sh
export MISE_ZIG_VERSION=0.15.2 MIX_TEST_PARTITION=_wgn_devserve TEST_PORT=4148
mix format --check-formatted config/runtime.exs
mix compile --warnings-as-errors
MIX_ENV=test mix ecto.create --quiet
MIX_ENV=test mix ecto.migrate --quiet
mix test
```

Format and compile exit 0. Initial test dependency build emitted Tesla deprecation; Hex reported existing retired/advisory packages. Full `mix test` twice, seeds 39931 and 164032 (second after assets built): exit 2, `7 features, 633 tests, 2 failures, 7 skipped` both times:

```
1) test empty, running, streaming and terminal dock states link to the same question (WeGoNextWeb.AnalysisEntryFeatureTest)
   test/features/analysis_entry_test.exs:93
   ** (Wallaby.ExpectationNotMetError) Expected not to find 1 visible element that matched the css '#analysis-dock', but 1 visible element was found.
   code: browser |> Entry.close_dock() |> Entry.assert_closed()
   test/support/pages/analysis_entry_page.ex:39; test/features/analysis_entry_test.exs:106
2) test browse, ask, stream, reload and inspect dark desktop and narrow states (WeGoNextWeb.AnalysisFeatureTest)
   test/features/analysis_test.exs:51
   ** (Wallaby.ExpectationNotMetError) Expected not to find 1 visible element that matched the css '#follow-up-context', but 1 visible element was found.
   code: |> AnalysisPage.follow_up_shots(
   test/support/pages/analysis_page.ex:263,254; test/features/analysis_test.exs:314
```

Temporarily removed only my config patch, confirmed clean git status at `506059a0526275d8d359ea04ec2eda8f1fe59394`, same env and test DB: `mix test test/features/analysis_entry_test.exs:93 test/features/analysis_test.exs:51` → seed 787284, identical two messages above, `2 tests, 2 failures (2 excluded)`. Restored patch. `mix test --exclude feature` still includes the first failure: `629 tests, 1 failure, 6 skipped (11 excluded)`. `MIX_ENV=test mix ecto.drop` dropped the isolated test database; no we_go_next databases remain.

## Standards

No open findings. Config-only application diff, no medallion changes, skill reference linked, no CLI edits. Ticket copies explicitly authorized. Declined unrelated dependency updates.

## Spec

WGN verified. Loader proof replaces literal ls by coordinator decision. GW2 and live installation deferred as directed. Independent recipe replay remains for coordinator if enforcing ticket's non-author clause. No assertion that this substitutes for sk-9ro.3's real dispatch.

## Risk

Fixed preview SSL mismatch and confined preview listener to loopback. Live proof above (level 5). Config.Reader compared base and patch with synthetic URL, PORT and PREVIEW=1: `{env, equal_to_base, ssl}` → `{:dev,false,false}`, `{:test,true,true}`, `{:prod,true,true}`. Without overrides dev and test matched base. No outstanding change-related Critical/Important findings. Declined GW2 activation and unrelated Wallaby fixes. Ready for WGN/config handoff, not ticket closure for both apps.
