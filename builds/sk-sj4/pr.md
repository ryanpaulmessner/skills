## Summary

`launch.py` starts work only on an unexpired docket grant for that ticket and job. That covers new builds, mockup rounds, fix rounds, step-ups, resume, restart and the build after a design pick. Free capacity, a place at the front of the queue or a reply to a slot request no longer admits a start. This closes the start race where another repo's build took the slot in the minute after `ready`.

```diff
 launch.py start / round / fill / step-up / resume / restart / after-pick
-  admit when capacity remaining > 0, or the ticket is next, or the terminal is live
+  admit only on a granted[] entry for (ticket, job) that hasn't expired
+  finishing jobs: slot ask → send only on a granted entry (an ask reply alone isn't enough)
+  restart → asks for resume
   --self: slot self; handing a self build to a worker → docket slot release <ticket> first, then start asks for resume
   docket without the slot verb → today's checks unchanged
```

Tickets: sk-sj4

## Evidence

- **Before:**
  - `test_new_start_refuses_free_capacity_without_grant` exited 0 instead of 2
  - a live round was sent with no grant, and with another job's grant
- **After:** with fake docket and Herdr processes, the CLI tests cover:
  - a matching grant
  - no grant despite free capacity, and no grant despite being next
  - a lapsed grant
  - the wrong ticket or job
  - a refused live-terminal send that leaves loop.md unchanged
  - split commands, older docket, and the explicit self handoff
- Also fixed:
  - a close-out test fake that claimed slot support but returned no grants
  - a failed support check that could hide a failed self preparation
- Gates at 97607a9: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons all pass.

Not exercised: a real grant and terminal start, so no real slot was taken. The fallback continuation is sk-0kq.8's. No Try it here: the next launch after merge is the Try it.

## Merge Danger

**Door:** two-way

**Blast Radius:** every build start

Every coordinator's launches now wait for docket's grant. Older docket keeps today's checks.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
