## Summary

The variable that names a devserve preview's owner is now `DEVSERVE_OWNER`. The old name still works, so running builds, the live preview and briefs already written are unaffected.

```diff
 devserve: preview owner
-  FOREMAN_SESSION, else the OS user
+  DEVSERVE_OWNER, else FOREMAN_SESSION, else the OS user   # empty counts as unset
 dispatch: launch command and brief template
-  env FOREMAN_SESSION=<build-name> pi ...
+  env DEVSERVE_OWNER=<build-name> pi ...
```

Also carries the coordinator's pending records: sk-d3m reset to open with its stage, and a new guard ticket.

## Evidence

- **Before:** the owner-resolution test against the old expression failed two subcases (new name only: `'os-user' != 'new'`; both set: `'old' != 'new'`).
  **After:** six subcases pass, including empty values.
- Real previews through the integration fixture, one started with only the new variable and one with only the old: owners `{'one': 'new-only', 'two': 'legacy-only'}`.
- The live We Go Next preview (owner `try-it-sk-9ro.5`, port 4120) is listed identically before and after.
- Coordinator rerun after merging main: `DEVSERVE_INTEGRATION=1` suite 46 tests OK; dispatch script tests OK; `scripts/check.py` 0 errors. `rg FOREMAN_SESSION` in skills shows only the fallback read, its test, and one sentence in the devserve skill.

**Not verified:** no build has yet been launched with the new variable through the dispatch skill's reworded command.

## Merge Danger

**Door:** two-way

**Blast Radius:** previews

An environment variable is an interface: anything outside this repo that sets `FOREMAN_SESSION` keeps working through the fallback.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
