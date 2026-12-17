## Summary

README line for the pi guard, updated at the close of the Guards epic (sk-8d0). All three children are merged (pull requests 26 and 35).

```diff
-The optional house-guard extension runs Claude Code's Bash hooks in pi and requires separate setup.
+The optional house-guard extension runs Claude Code's Bash hooks in pi, stops pi's edit and write
+tools from changing the docket owner's records, and requires separate setup.
```

Also carries the coordinator's ticket closes and question records for sk-nda.5, sk-8d0.1 and sk-9rl.

## Evidence

- **Before:** the README described only the Bash hooks.
  **After:** it matches what is on main: `python3 pi/house-guard/live.py` prints a refused write to a Go mark and an allowed write to `notes.md`; `node pi/house-guard/test.ts` prints `all ok`.
- `python3 scripts/check.py`: 0 errors. `docket check`: valid.
- No Try it section: one sentence of documentation.

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

🤖 Generated with [Claude Code](https://claude.com/claude-code)
