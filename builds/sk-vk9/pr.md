## Summary

Dispatch is ready for docket-nwi.13's build slots. It reads the new `granted` pickup, and every finishing job asks docket for a slot before sending anything. Until the installed docket has `docket slot`, everything runs as today.

```diff
 go-state.py
+  pickup granted = work (start or send now)
 launch.py
   start (new job)
-    pickup unclaimed, or waiting_for_slot in capacity next
+    … or granted in capacity next
   round --from        → slot_ask(fix_round), or step_up when the stuck rule applies
   resume              → slot_ask(resume)
   go after a design   → slot_ask(after_pick), before any prepare write
   go --self           → docket slot self; a failed prepare releases it
+  slot_ask: granted → send; waiting → "waiting for a slot; nothing sent; rerun on the grant"; refused → docket's message
 closeout.py retire
+  a self build's slot is released (a refused release only warns)
```

Tickets: sk-vk9

## Evidence

- New tests cover the cases below. `check_round_pickup` gets four more.
  - go-state reads `granted` as work.
  - start on a grant: starts when in next, refused when not.
  - round: asks, then sends.
  - round while waiting: sends nothing, and loop.md stays byte-identical.
  - round with a refused ask: stops with docket's message.
  - rerun on a held grant: doesn't ask twice.
  - docket without the `slot` verb: today's behaviour.
  - resume: asks first.
  - build after a design pick: asks before prepare.
  - `--self`: takes its slot and releases it on a failed claim.
  - retire: releases the slot, and continues when the release is refused.
- Dispatch suites: 748 OK on the current Python and on 3.9. `verify-factory-stage-log`: no rule breaks (the `factory_step` calls moved into `prepare_build` unchanged).
- JSON shapes come from docket's nwi.13 notes and source. They haven't been run against a live docket with `slot`, because the installed docket doesn't have it yet.

No Try it until nwi.13 is installed.

## Merge Danger

**Door:** two-way

**Blast Radius:** every launch

Without `docket slot`, behaviour is unchanged. Once nwi.13 lands, a finishing job that docket doesn't grant sends nothing and says so.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
