## Summary

The factory runner can now retire a build the owner abandoned, and can record which recovery agent it started for a hold. Runner row 34 said "log end; `retire --keep`", but `retire --keep` demanded a step, question or hold target and then tried to log a stage after `end`, so the row could not run. Foreman keeps row 34 switched off until this lands.

```diff
 closeout.py retire T --keep REASON
   --step … | --question … | --waits-on …
+  --abandon        # after a logged end: no ask, no hold, no stage write

 loop_record.py event T
   hold | recovery | fallback | needs-coordinator
+  hold-recovery --hold-index N --recovery ADDRESS
```

- `--abandon` needs `end` already logged in both the loop and docket. It keeps tickets open and leaves existing asks and holds as they are.
- It skips only the owner-record and stage writes. The worktree, branch and terminal checks still run: an unpublished commit or a live child still refuses.
- `hold-recovery` appends a receipt that links a recovery agent's address to an earlier hold by its stage-log row. The hold row itself is not rewritten. Repeating the same link appends nothing; a different address for the same hold is refused.
- Row 34 in the spec and `factory.yaml` now names the command. The stage-log model covers "runner logs end, then retire writes no stage".

## Evidence

Nothing to try by hand: runner-facing commands.

- **Before:** `python3 -m unittest test_closeout.FactoryStageTest.test_retire_keep_abandon_reuses_runner_end_without_an_ask`

  ```text
  unrecognized arguments: --abandon
  ```

  **After:** the same test passes; `python3 -m unittest -k abandon test_closeout` runs 8 tests, OK, including refusals for a live child and an unpublished commit.

- **Before:** `python3 -m unittest -k test_hold_recovery_links_an_address_without_rewriting_the_hold test_loop_record`

  ```text
  unrecognized arguments: --hold-index 2
  ```

  **After:** `python3 -m unittest -k hold_recovery test_loop_record` runs 4 tests, OK, including a read back through real docket in a scratch repo.

- Stage-log model: no rule breaks (826 and 3,115 states); all 16 mutants caught.

Not verified: a retire and a launch for the same ticket running at the same moment.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner

`retire` without `--abandon` behaves as before; the prepared-only check was restructured, and the existing retire tests cover it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
