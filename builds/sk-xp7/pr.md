## Summary

The pi guard's test suite passes again and describes how merges are approved now. Since the docket cutover the live hook reads docket's approval record, while the suite's merge tests still fed it question files, so 26 checks failed on main. The guard itself was blocking correctly; only the tests were stale. Only `pi/house-guard/test.ts` changes.

```diff
 merge tests in pi/house-guard/test.ts
-  fixtures: questions.json (answered accept, history head) + live.json
+  fixtures: a fake `docket pull show <url> --json` in the scratch checkout
+    allow: {"version":1,"pull":…,"head":…,"approved":true,"reason":"owner_approved"}
+    refusals: approved false, numeric approved, wrong reason, boolean version, extra key,
+              duplicate key, wrong number, wrong repo, missing head, moved head,
+              stale approval with an updated pin, non-zero exit with valid output,
+              malformed JSON, docket missing, missing/duplicate pin, --auto

 "scratch hook" block (a hook that exits 2 silently must still block)
-  simulated hook compared questions.json history to gh pr view
+  tests silent exit 0 and exit 2 directly, including pi's fallback message
```

## Evidence

- **Before:** on main, `nice -n 19 node pi/house-guard/test.ts` → 306 ok, `26 FAILED`.
  **After:** 336 ok, `all ok` (rerun by the coordinator). All seven accepted spellings of the pinned merge command are allowed with the record and refused without it.
- `rg -n 'questions.json|history' pi/house-guard/test.ts` → no matches.
- `python3 pi/house-guard/live.py` → the three expected lines; `python3 scripts/check.py` → 0 errors.

**Not verified:** the suite uses a fake docket and a fake `gh`; real approvals were proven separately by the first real merges after the cutover (skills pull request 84).

## Merge Danger

**Door:** two-way

**Blast Radius:** tests

Test file only. The suite runs against the hooks installed on the machine, so a future change to dotfiles' merge hook can fail it again; that is its purpose.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
