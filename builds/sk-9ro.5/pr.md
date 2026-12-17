## Summary

devserve now accepts a home-anchored `path` and `env_file` in `apps.toml`, so an app entry can be tracked in a public dotfiles repo without a login name or machine path (dotfiles ticket dot-7zo.18 is waiting on this).

```diff
 load_config: for path and env_file
+  first component is exactly ~ or $HOME  ->  replace with the home directory
   must be absolute and free of unsafe characters   # now checked after expansion
   everything downstream sees absolute paths, as before
```

No expansion anywhere else: not in `start`, `migrate`, `seed` or `env`, no `~user`, no other variables. `builds/sk-9ro.5/apps.toml` and the recipe in `configuration.md` now use the `~` form.

## Evidence

- **Before:** `test_home_anchors_expand_only_in_path_fields` failed with `ValueError: stub: path must be an absolute literal path` for both anchors.
  **After:** it passes; both proposed stanzas load to the same app objects as their absolute forms from the previous commit.
- Real preview with the `~` stanza (scratch config, We Go Next worktree, the real `~/.local/share/devserve/pg.env`): `devserve up` printed `http://127.0.0.1:4120`, `GET /` returned 200, `devserve down <unit> --drop-db` left `LoadState=not-found` and no database.
- Coordinator rerun on the branch: `DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts`: 45 tests, OK; no previews left; `scripts/check.py`: 0 errors. `grep -c` for the login name in `apps.toml`: 0.

**Not verified:** the tmux backend was not exercised with a real app, only by its suite. The coordinator did not rerun the We Go Next preview; that happens after dotfiles links the real file.

## Merge Danger

**Door:** two-way

**Blast Radius:** config

Absolute paths load unchanged. The error text for a bad path changed from "must be an absolute literal path" to "must be absolute after home expansion".

🤖 Generated with [Claude Code](https://claude.com/claude-code)
