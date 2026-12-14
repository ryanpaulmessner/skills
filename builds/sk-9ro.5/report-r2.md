# sk-9ro.5 round 2 — portable devserve paths

Ready for coordinator publication. Fast-forwarded `feat/sk-9ro.5-register-apps` to main `265bdae450c3e8ef6ca91102a4d9487c81c2846b`. Two local commits, no push:

- `c232d64a967bf9100620f0a3f8f7534491eb5db9` — load-time expansion and regression test.
- `21415e60e2588a87965cffc3d87608eb881094ac` — example, field contract, recipe and both stanzas in `builds/sk-9ro.5/apps.toml` in the **skills-apps worktree**.

Only `path` and `env_file` accept `~` or `$HOME` as the entire first component. Expansion happens once before absolute-path and unsafe-character validation. No shell or general variable expansion. No edits to dotfiles, the login file, WGN or tickets. Pre-existing untracked `.pi/` untouched.

## Evidence

From `skills/devserve/scripts`, `python3 -m unittest test_devserve.ConfigTest.test_home_anchors_expand_only_in_path_fields` before the change: `FAILED (errors=2)` — both anchors raised `ValueError: stub: path must be an absolute literal path`. After: `Ran 1 test ... OK`, `python3 -m unittest test_devserve` → 9 OK. Tests cover bare anchors, home with spaces, literal suffix, invalid expanded homes, relative paths, unsupported anchors, unchanged command arrays and env. Compared both committed stanzas through `load_config` with the absolute TOML from `git show 265bdae:builds/sk-9ro.5/apps.toml`: equal. `grep -c rpmessner` → 0; `/home/|/Users/` → 0.

For the live test I put `skills-apps/skills/devserve/scripts` first on PATH (the installed link still targets main), exported `DEVSERVE_CONFIG_DIR=/tmp/sk-9ro.5-r2.BUnKJX` containing only the WGN stanza with `path = "~/dev/games/wow-addons/we_go_next_dev/we_go_next"` and `env_file = "~/.local/share/devserve/pg.env"`, and ran from the WGN worktree's `we_go_next` directory. No Ask click.

```
FOREMAN_SESSION=skills-apps devserve up
http://127.0.0.1:4120
devserve ls --json
{"main_units": [], "previews": [{"app": "we_go_next", "branch": "feat/sk-9ro.5-devserve", "database": "we_go_next_preview_we_go_next_e0a5cbd7d0d7", "missing": false, "owner": "skills-apps", "port": 4120, "state": "running", "unit": "devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service", "url": "http://127.0.0.1:4120", "worktree": "/home/rpmessner/dev/games/wow-addons/wgn-devserve/we_go_next"}]}
GET / → 200 OK, WoW Raid Diagnostic Tool — No Encounter Documents
devserve down devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service --drop-db
devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service removed
devserve ls --json
{"main_units": [], "previews": []}
systemctl --user show devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service -p LoadState
LoadState=not-found
select count(*) from pg_database where datname='we_go_next_preview_we_go_next_e0a5cbd7d0d7'; → 0
```

## Review against 265bdae...HEAD

- **Standards:** no findings. Four allowed files, no new dependencies, one parser boundary. `git diff --check` clean.
- **Spec:** no findings. Exact anchors only, no expansion in other fields. Examples and handoff use `~/`. GW2 live activation was outside this round.
- **Risk:** no open findings. Existing absolute forms produce identical app objects (asserted against base). Git common-dir matching and systemd EnvironmentFile worked live. tmux read_env and worktree enumeration consume the same loaded config; no second expansion. `ls --json` omitted config. Only systemd exercised with the real app.

## Final gates

- `python3 -m unittest discover -s skills/devserve/scripts` → Ran 45 tests in 0.008s, OK (skipped=34).
- `DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts` → Ran 45 tests in 66.219s, OK.
- `python3 scripts/check.py` → 68 skills, always-on ~2468/2500 tokens, 0 errors.
- `docket check` in main → `{"valid":true,"errors":[]}`.

Remaining: coordinator publishes; after merge, dot-7zo.18 can take the WGN stanza. GW2 remains proposed only as in round 1.
