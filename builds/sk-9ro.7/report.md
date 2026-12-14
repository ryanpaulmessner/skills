# sk-9ro.7 — Partial: GW2 preview running; installation pending

The scratch preview is live. Hand `skills-gw2/builds/sk-9ro.7/apps.toml` to the dotfiles coordinator. I did not change installed config, publish branches or close the ticket. A cold third-party compile warns; GW2 itself compiles without warnings.

## Try it

Open http://127.0.0.1:4131/ now. Expect GW2 Account Intelligence, a no-snapshot message, Daily farm and Next world bosses. No sync needed. To start again, use the URL printed by:

```sh
cd /home/rpmessner/dev/games/gw2-devserve
DEVSERVE_CONFIG_DIR=/tmp/tmp.3w3JQQLCOL DEVSERVE_OWNER=try-it-sk-9ro.7 devserve up
```

To remove this preview and its data:

```sh
DEVSERVE_CONFIG_DIR=/tmp/tmp.3w3JQQLCOL devserve down devserve-gw2-gw2_devserve-5c8eea9a365c.service --drop-db
```

The scratch directory is temporary. Once installed, omit DEVSERVE_CONFIG_DIR.

## Changes and recipe gaps

- Skills `a86e0688f02fdcfed23cdbba6dddb453c293299e` against `abf171f5fa56201109fc4b15c8c352a4bea454b7`: stanza and reference edits in `skills/devserve/configuration.md`. SKILL.md already points there.
- GW2 `6c7114c0d5648c5e1a1bdf6b0ca6d2dd65dd8267` against main `08f3f2c`: runtime dev URL and preview overrides. PORT already worked. MIX_TEST_PARTITION already isolates tests.

I followed the recipe first. The portable command path and data choice needed clarification; I then checked the earlier proposed stanza. Gaps and fixes:

1. A literal URL override inherited Phoenix's sensitive connection diagnostics. Disable them when supplying a URL.
2. A home-relative mise shim won't expand in argv. Added a systemd Mix version probe: both environments ran Mix 1.19.5 / OTP 28. Bare `mix` worked throughout.
3. Copying only the example misses collisions. Copy installed registrations first, append the proposed block and validate before starting. A separate scratch overlap at 4129 made `devserve ls` exit 1 with `overlapping ports: we_go_next and gw2`.
4. The example includes an app-specific role and assumes copy. Omit unused env; prefer fresh unless existing data is needed. GW2 has a seed file (comments only) and no need for copied jobs.
5. Checking only after teardown could query the wrong cluster. Added the before/after count query using a local catalog login. No need to read pg.env. That login cannot SELECT oban_jobs; no job-table inspection claimed.

App-specific checks, not recipe gaps: `mix deps.get`, `mix assets.setup`, `mix assets.build` avoid normal DB setup. No dev SSL requirement. Oban schedules SyncAccount every six hours. Dev PREVIEW=1 disables plugins (also Pruner and Lifeline), not queues. Dashboard first load can enqueue local gold recomputation; the minute tick updates display times. API calls use Req.get; writes stay in the preview DB. Watchers build local assets. No automatic external writes or spending found.

## Evidence and gates

- `evidence/up.json`: owner try-it-sk-9ro.7, GW2 worktree, port 4130. `evidence/status.txt`: Req GET `/`, `/legendary/30698`, `/collection/1` all HTTP 200 (initial HTML, not async detail data). `evidence/home.png`: Chromium dashboard.
- `evidence/teardown.txt`: gw2_preview_gw2_devserve_5c8eea9a365c catalog count 1 → 0, GW2 registry empty, systemd LoadState=not-found. `evidence/restart.json`: running on 4131, count back to 1, dashboard HTTP 200 with expected heading.
- `mix compile --force --warnings-as-errors`: 57 files, no warnings. `MIX_TEST_PARTITION=_devserve mix precommit`: 2 doctests, 54 tests, 0 failures, no warnings on final run. Confirmed gw2_test_devserve in pg_database. Cold dev/test dependency builds warned about an unused clause in Oban.Repo.expected_error?/1 (`deps/oban/lib/oban/repo.ex:253`); deps.get also flagged package advisories. Dependency maintenance outside scope, recommend follow-up.
- `python3 scripts/check.py`: 68 skills, ~2470/2500 tokens, 0 errors. `python3 -m unittest discover -s skills/devserve/scripts`: 46 tests, OK (34 skipped). `docket check` in skills main: valid, no errors; stale go marks sk-8d0 and sk-9ro.5. Both diffs clean under `git diff --check`.

## Standards

Ready. Reviewed both three-dot diffs in-session. Small config-only GW2 change; no new dependency, test DB or app refactor. Skills edits stay in the existing reference and handoff. No findings. Declined: unrelated untracked `.pi/`.

## Spec

Ready for handoff. Exact committed stanza matches scratch suffix. Both starts in range, clean teardown, owner and worktree verified. No Critical or Important changes needed in either diff. Declined: installation belongs to dotfiles; cold dependency warning noted above.

## Risk

Ready for fresh previews. Config.Reader probe failed before the override and passed after. Compared runtime config against main: identical for plain dev with variables absent and for prod/test with preview variables supplied. Merged preview config through Oban.Config.new: no plugins, default queue 10 and sync queue 1. The registration uses fresh data, not a clone of pending jobs. Declined: copied-data previews and live account sync were not exercised.
