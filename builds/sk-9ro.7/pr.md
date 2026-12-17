## Summary

The "Add a Phoenix app" recipe, corrected by a session that did not write it while it registered GW2 with devserve. Five places it had to guess are fixed in `skills/devserve/configuration.md`, and the GW2 entry is staged for the dotfiles-managed config.

```diff
 skills/devserve/configuration.md, Add a Phoenix app
+  when the app takes DATABASE_URL in dev, turn off Phoenix's sensitive connection diagnostics
+  check the Mix the unit will run (systemd probe) instead of a home-relative shim path
+  copy the installed registrations first, append the new block, validate before starting
+  leave out env the app does not use; prefer data = "fresh" unless existing data is needed
+  count the preview database before and after teardown, on the right cluster
 builds/sk-9ro.7/apps.toml
+  [[apps]] name = "gw2", ports 4130-4139, data = "fresh"     # to hand to dotfiles
```

The GW2 side (its dev config honours `DATABASE_URL` and `PREVIEW=1`) is a separate pull request in the GW2 repo. Also carries the coordinator's pending ticket and question records.

## Try it

A GW2 preview is running from the build's worktree: open http://127.0.0.1:4131/. You should see "GW2 Account Intelligence" with a no-snapshot message, Daily farm and Next world bosses. It has its own empty database and syncs nothing by itself.

## Evidence

- **Before:** the recipe had only been followed by the build that wrote it; GW2 could not be registered (no commits).
  **After:** from a GW2 worktree with a scratch copy of the installed config plus the new entry, `devserve up` printed a URL on 4130; `/`, `/legendary/30698` and `/collection/1` returned HTTP 200; `devserve down --drop-db` left the preview database count at 0 and the unit not found; a second `up` came back on 4131.
- An overlapping range (4129) makes `devserve ls` exit 1 with `overlapping ports: we_go_next and gw2`.
- Coordinator check: http://127.0.0.1:4131/ returns 200 with the expected heading. `python3 scripts/check.py` 0 errors; devserve unit tests OK.

**Not verified:** the entry is not installed yet, so the preview above uses a temporary config folder; copied-data previews and a live account sync were not exercised. The GW2 pages were checked as initial HTML, not their async detail data.

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

🤖 Generated with [Claude Code](https://claude.com/claude-code)
