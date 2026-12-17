## Summary

The house scripts run on Python 3.9, which is what the owner's second machine has. Before, the board check, close-out, the repo gate, the upstream sync and the preview tool all stopped at `import tomllib` (Python 3.11 and later).

```diff
 skills/dispatch/scripts/
+├── house_toml.py        # uses tomllib when present; otherwise a small reader for the shapes the
+│                        # house configs use, refusing anything else with the line number
 ├── go-state.py          # reads docket config through house_toml; hold times parse on 3.9
 └── closeout.py          # reads docket config through house_toml
 scripts/
+├── house_toml.py -> ../skills/dispatch/scripts/house_toml.py      (link, one copy)
+├── test_python39.py     # fails if a house script imports tomllib directly or uses post-3.9 grammar
 ├── check.py, sync.py    # read catalog.toml through house_toml
 skills/devserve/scripts/
+├── house_toml.py -> ../../dispatch/scripts/house_toml.py          (link, one copy)
 └── devserve             # reads apps.toml through house_toml; one-line error if the link is broken
 AGENTS.md                # house minimum Python 3.9 and the command to test it
```

A second 3.9 difference turned up only against the real board: docket's timestamps (`…905031462+00:00`, nine fractional digits, or a trailing `Z`) are rejected by 3.9's date parser. Fixed in `go-state.py` for old Pythons only.

## Evidence

- **Before**, under CPython 3.9.25: the dispatch suite had 186 failures of 229 and the `scripts` suite could not import.
  **After**, rerun by the coordinator under 3.9.25 and under the current Python: dispatch 229 OK, `scripts` OK, devserve 52 OK (34 skipped, opt-in integrations), `scripts/check.py` 0 errors, `scripts/link.py` dry run 136 actions, and `go-state.py` run against this repo's real board on 3.9 exits 0 with a sensible board.
- The small reader is compared for exact equality with `tomllib` on the real `catalog.toml`, a docket config sample and the documented `apps.toml`; malformed or unsupported input raises with the line number.
- `node pi/house-guard/test.ts` → all ok (build's run).

**Not verified:** nothing was run on the second machine. On a current Python the standard parser is still used, so the small reader only runs on 3.9 and 3.10; a config using TOML the reader does not know (multi-line strings, dates, nested tables beyond one level) is refused there rather than read.

## Merge Danger

**Door:** two-way

**Blast Radius:** old Pythons

Two symlinks are now part of the repo. A checkout or copy that does not keep symlinks breaks `scripts/check.py`, `sync.py` and `devserve` at import; devserve says so in one line.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
