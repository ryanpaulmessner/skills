## Summary

Builds can now keep a stage log in their loop record, and a tally reports progress toward the phase-1 bar of 10 builds. Nothing calls it yet; sk-xr6.4 wires it into dispatch.

```text
loop_record.py
  stage TICKET --to STAGE --reason R --evidence E --foreman ADDR
    graph = factory/factory.yaml transitions (read with check_factory, validated first)
    docket stage TICKET STAGE            # first: if docket fails, nothing is written
    append "- Stage log: {at, from, to, graph: allowed|off-graph, reason, evidence, foreman}"
  event TICKET --event fallback|recovery|hold|needs-coordinator ...
    append {kind: event, stage unchanged}
  tally [loop.md ...]
    builds with a log · whole flow (start→select … close-out) of 10 · off-graph steps · last 5 clean?
```

- **Append-only:** entries are only ever appended, under the same `flock` that `update` uses.
- **Refused:**
  - an unknown stage or event name;
  - a docket stage that disagrees with the log.
- **Abandon:** going from any stage to `end` is allowed, following `x-house.abandon`.

Tickets: sk-xr6.2

## Evidence

Nothing to try by hand until sk-xr6.4 makes builds call it.

- **Before:** no stage record. **After:** 18 new tests in `test_loop_record.py`:
  - an allowed change;
  - an off-graph change;
  - each event;
  - earlier entries are never rewritten;
  - a docket failure writes nothing;
  - abandon to `end`;
  - tally fixtures: 9 builds, 8 whole-flow, 3 off-graph steps, last 5 not clean.
- **Against real docket and `hc`, in a scratch repo:** the steps select → off-graph build → `event hold` → review left docket's stage at `review`. `tally` printed `off-graph steps: 1 in 1 builds`.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9 (612 OK each).

## Merge Danger

**Door:** two-way

**Blast Radius:** small

New subcommands only, and nothing calls them yet. `check_factory` is imported lazily, so other dispatch scripts don't depend on the factory.

Open for sk-xr6.4:
- docket's stage is set before the log write, so a failed write leaves docket one stage ahead. The next call refuses until someone fixes it.
- `docket doc show` lists the log lines under `unknown`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
