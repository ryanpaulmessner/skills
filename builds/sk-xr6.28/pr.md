## Summary

Builds run their recorded gates in a separate Herdr terminal and wait on it, so a tool timeout can no longer cancel the run. Tonight, three builds (sk-xr6.25, sk-yrv and sk-77o) lost their gate runs, and each needed a rerun of about 20 minutes.

```diff
 factory/workers/builder/worker.md  Build loop
+  Start closeout.py gate once in its own terminal (hc run --bg) and wait on that terminal until it exits;
+  never run the gate inside a timed tool call.
```

Tickets: sk-xr6.28

## Evidence

- **Drill:** three fresh Sol sessions per round, given a brief whose gates take 15 minutes:
  - **Before:** 1 of 3 planned a separate terminal. The other two planned foreground calls with longer timeouts.
  - **After:** 3 of 3 planned a separate terminal.
- **Safety:** a deliberate 5-second tool timeout on `hc wait` ended only the tool call. The gate process kept running, and a later wait returned its exit.
- **Gates:** run the new way, in terminal t43t. Both pass:
  - `scripts/check.py`
  - the dispatch suite

## Merge Danger

**Door:** two-way

**Blast Radius:** build prompts

One line in every build's rules.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
