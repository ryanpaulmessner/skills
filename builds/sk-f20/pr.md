## Summary

A question filed while retiring a build can now carry a recommendation and evidence, so docket shows them and stops warning.

```diff
 closeout.py retire <ticket> --keep REASON --question TEXT --option A --option B
+                            --recommend A --evidence builds/<ticket>/plan.md
   docket question new --ticket … --kind choice --title … --ask … --option A --option B
+                      --recommend A --evidence builds/<ticket>/plan.md
```

- `--evidence` may repeat. When it is left out, the primary ticket id is passed as evidence.
- Without `--recommend` no recommendation is invented.
- Both flags are refused without `--question`.

## Evidence

- **Before:** retiring sk-rep with a question printed `warning: missing evidence (--evidence)` and `warning: missing recommendation (--recommendation)`; the recommendation had to be written into the ask text.
  **After:** the retire command line run against a fake docket passes `--recommend Two --evidence docs/demo.md --evidence x-2` in order, passes `--evidence x-1` when none is given, and exits 2 before any external call when either flag is used without `--question`.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 286 tests pass, also under Python 3.9.

**Not verified:** how a real docket question renders the recommendation; no real question was created for this change.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Only `closeout.py retire` with `--question`. A retire question that gave no evidence now names its ticket as evidence.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
