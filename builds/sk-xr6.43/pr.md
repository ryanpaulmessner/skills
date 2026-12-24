## Summary

Two closeout tests added by PR 285 used the build name `build`. PR 286 then made `launch.py` require `<ticket id>-<slug>` names and name the launched terminal after `--name`. Each passed alone; together they fail on main, so every publish fails its gates on tests no build touched.

```diff
 test_go_after_pick_names_the_retire_command_then_launches
-  go x-1 --name build
+  go x-1 --name x-1-build
-  read code from the fixture's own tree
+  read code from the sibling folder named for the build (x-1-build)

 test_retire_keeps_a_live_answered_design_round
-  overwrite the terminal list with the fixture's stock terminals
+  keep the terminal the fixture launched and mark it live
```

Only `skills/dispatch/scripts/test_closeout.py` changes. `launch.py` and `closeout.py` are untouched.

## Evidence

Nothing to try by hand: test fixtures only.

- **Before** (main at feb7eff): `python3 -m unittest -k test_go_after_pick_names_the_retire_command_then_launches -k test_retire_keeps_a_live_answered_design_round skills/dispatch/scripts/test_closeout.py`

  ```text
  AssertionError: 'live terminal t1' not found in 'refused at check_retire x-1: cannot verify ownership of t1 ...'
  Ran 2 tests
  FAILED (failures=2)
  ```

  **After** (8e4db31), same command:

  ```text
  Ran 2 tests
  OK
  ```

## Merge Danger

**Door:** two-way

**Blast Radius:** tests

Unblocks the gates of every open skills publish; reverting only brings the two failures back.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
