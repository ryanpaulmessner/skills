## Summary

Every build start and every finishing turn now takes its slot through docket first, so two coordinators can no longer both start on the same free slot and push the machine past its build limit. Before, a grant without an `admission` pin started without any docket call, and a resume sent to a live build used no slot at all.

```diff
 launch.py go|start|round|resume|review send
-  grant without admission → start directly (no docket call); --self → docket slot self
+  every grant → docket slot redeem TICKET JOB granted[].id --json
+    check state, ticket, job and id; label the terminal docket.launch=<id>; then start or send
+    start from launch.admission.tip only when docket returns one
+    --self → redeem --self (state running, job self)
+  receipt kept across an uncertain reply; reconciled against capacity.launching[] and Herdr
+  docket slot launch-failed only when no start happened and none can still happen
```

Tickets: sk-xr6.74

## Evidence

- **Before:** a plain `new` grant started `hc run` with no `docket slot redeem` call.
- **After:** CLI tests: redeem comes before `hc run`, and the terminal carries `docket.launch=<id>`; a refused redeem starts nothing; a mismatched launch or self id refuses; a lost reply is reconciled from the receipt and never submits the same turn twice; a resume sent to a live build redeems, labels, then sends; `launch-failed` is called only when nothing started. Six closeout integration tests now use fake docket replies in the docket-nwi.33 shape; no closeout code changed.
- **Live check on this machine** (docket 03b22871 with docket-nwi.33): the coordinator started sk-xr6.83 on its real grant with this branch's `launch.py`. `docket capacity --json` showed grant 169592 under `granted`, then under `launching`, then sk-xr6.83 in `ids` with `running` going from 5 to 6. The new terminal t72x carries `docket.launch=169592`, and neither the launch nor `docket check` printed "Started without a slot grant".
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** every coordinator's build starts and finishing turns, in every repo

Needs docket with docket-nwi.33 (main 03b22871 or later), installed on this machine at 19:54 on 2026-12-22; an older docket's grants refuse with a message naming that requirement.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
