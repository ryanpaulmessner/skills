## Summary

"resume <ticket>" sent to a build the owner stopped is now its own instruction kind, and the factory runner has a row that acts on it. Before, an instruction was either `stop` or `ordinary`, and the runner table had no row for anything arriving while a build was held by an owner stop, so a resume would have sat unhandled. The owner chose this behaviour in question `sk-q-26411cb89cf005d9`: a resume releases the stop and the build continues; any other instruction to a stopped build stays pending for a coordinator.

```diff
 go-state.py --grants  ->  pending_instructions[].kind
   stop | ordinary
+  resume            # text is exactly "resume <its own ticket id>", the words the stop reason gives

 x-runner rows
-  36  * / owner_hold / held / []
+  36  * / owner_hold / held / [log_hold, instruct_stop]
+  40  held / owner_resume / guard matching_owner_stop / return_to / [instruct_resume, log_recovery]
```

- Row 40 is separate from row 39: row 39 observes a release that already happened; row 40 requests one. Its guard needs a pending resume recorded after this build's completed stop, with the ticket still held on that stop.
- Row 36 now lists what it does: log the hold and, for a stop, run `instruct.py stop`. It still starts no recovery agent.
- How a stop works, the note format and what `instruct.py outcome` releases are unchanged. A coordinator handles `resume` with the same outcome command as before.

Left for follow-up, as the build reported: a typed owner abandonment fact for row 34, and a question or step reference on a recovery result for rows 38 to 39.

## Evidence

Nothing to try by hand: runner-facing output and table rows.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py -k pending_instruction_kinds_on_empty_board` listed the resume as `ordinary`.

  **After:** the test passes (module: 60 tests, OK). It also covers a stop taking precedence, the wrong ticket, extra words, wrong case and an extra space, all of which stay `ordinary`.

- **Before:** `python3 -m unittest discover -s scripts -p test_check_factory.py -k held_owner_stop` found no guarded row.

  **After:** passes (module: 37 tests, OK); `python3 scripts/check_factory.py` reports `11 stages, 9 workers, 0 errors`.

- `test_instruct.py`: 10 tests, OK, including a real outcome run that releases an instruction-linked hold and leaves a replacement hold alone.

Not verified: a live foreman runner taking row 40; foreman adopts the event, guard and effects at a pin bump.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator's `go-state.py` output can now show kind `resume`; `dispatch/SKILL.md` step 1 tells them to handle it like `ordinary`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
