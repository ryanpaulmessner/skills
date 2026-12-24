## Summary

The runner's seven agents are now factory workers. Each one's file pins its harness, model, reasoning level and timeout, so changing a model is a one-line edit. One launcher command starts any of them, and a validator checks what they write back.

```diff
 factory/factory.yaml
+  x-house.runnerWorkers: [reviewer, briefer, writer, answerer, recovery, follow-up, presenter]
 factory/workers/<each>/worker.md
+  harness {type: pi, model, reasoningLevel}, timeoutSeconds; its job, packet and result
+  strong (Opus, high): reviewer, briefer, answerer, recovery, follow-up
+  cheap (Haiku): writer, presenter
 launch.py
+  worker NAME TICKET [--round N] [--packet FILE]
+    hc run as a child of the caller, labels ticket / runner.worker / runner.round, model fallback applied
+    first message = worker prompt + "Read <absolute packet path>"; prints JSON (address, worker, harness, model, round, timeout_seconds)
 validate_result.py
+  verdict FILE [--head SHA]   front matter per decision 21
+  recovery FILE               JSON per decision 22
```

Tickets: sk-xr6.16

## Evidence

- **Before:**
  - the factory check accepted a worker with no launch fields
  - `launch.py` didn't know `worker`
  - the validator let through malformed and stale verdicts and bad recovery records
- **After:** fake-Herdr tests start all seven workers. They cover:
  - pi and guarded agy command lines
  - fallback
  - parent and labels
  - a large packet kept off the command line
  - acceptance 16: changing only the model line changes only the model in the command line
- An agy launch no longer overwrites a different local hooks file. It refuses, and no terminal starts.
- The OFS schema check passes for nine workers.
- Gates at 0844df2: `scripts/check.py`, `unittest -s scripts`, the verify-factory-stage-log check, and the dispatch suite on both Pythons all pass.

Not exercised: a live agent start or a real provider turn. No Try it: the runner (fm-0v5) is the first caller.

## Merge Danger

**Door:** two-way

**Blast Radius:** factory check

Adds workers and a launcher subcommand. Builder and coordinator launches are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
