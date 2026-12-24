## Summary

Passing gates now keep their timing lines, so docket can see where gate time goes. Before, `closeout.py` kept a gate's output only when it failed, and docket's `gate: <step> Ns` lines were lost on every passing run.

```diff
 gates.json  gates[]
-  {command, exit, time}
+  {command, exit, time, timing: ["gate: build 12s", "gate: total 30s (including slot wait)", …]}
+    only output lines starting with "gate: ", stdout then stderr; [] when there are none
 failure logs: unchanged
```

Tickets: sk-xr6.84

## Evidence

- **Before:** a passing gate printing `gate: build 12s` among other lines left no trace of it in `gates.json`.
- **After:** exactly its `gate: ` lines are recorded in order; a quiet gate records `[]`; a failing gate still writes its full log, including non-timing text. `publish` reuse, `regate`, `approved` and `queue` accept the new records.
- **Merge approval:** the `verify-merge-approval` check accepts records with and without `timing` and still rejects a failed gate that carries timing (68 ExactGates cases, no rule breaks).
- **Gates:** `scripts/check.py`, the stage-log and merge-approval checks, and the dispatch and `scripts` suites on both Pythons, all pass.
- Raised by the docket coordinator from docket-nwi.51.

## Merge Danger

**Door:** two-way

**Blast Radius:** `gates.json` records written by every repo's gates

Readers ignore the new field.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
