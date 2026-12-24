## Summary

On a machine that lacks one of the upstream source folders, the gate now names the folder and the command that fetches it, once per source.

```diff
 python3 scripts/check.py        (a source folder from catalog.toml is absent)
-FAIL security-audit: from: source path ~/dev/utils/skill-sources/<name> missing for '<source>:<path>'
-  … one such line for every skill and drop entry that uses that source
+FAIL upstream: <source>: source path ~/dev/utils/skill-sources/<name> missing; run git clone <repo> <path>
```

- The gate still fails with an error for the missing source; only the message and the count change.
- README, under Install: one line saying to run the gate on a new machine and use the commands it prints.

## Evidence

- **Before:** on the owner's second machine the gate printed `source path missing for cloudflare:skills/security-audit` with no hint that the folder simply had not been fetched there.
  **After:** a test catalog with one absent source used by two skills exits 1 with one line: `FAIL upstream: example: source path /tmp/…/upstream skills missing; run git clone https://example.org/skills '/tmp/…/upstream skills'`. A present source prints nothing new and exits 0.
- An existing but empty source folder still fails as before with its "matches nothing" errors.
- `python3 scripts/check.py` here: 68 skills, 0 errors.
- `python3 -m unittest discover -s scripts`: 7 tests pass, also under Python 3.9. `python3 -m unittest discover -s skills/dispatch/scripts`: 324 tests pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Message text of one gate error. Nothing is fetched or changed by the gate itself.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
