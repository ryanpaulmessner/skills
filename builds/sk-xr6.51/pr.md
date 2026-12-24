## Summary

After the owner has tried a build, the factory runner now starts the worker that writes its pull request. Runner row 22 (trying to `writing_pr` on `presented`) listed only `log_publish`, while row 18, which enters the same state, also starts the writer. After a try-it nothing started the PR writer and the build sat in `writing_pr` until the timeout row fired.

```diff
 row 22  trying / presented -> writing_pr
-  effects: [log_publish]
+  effects: [log_publish, start_pr_writer]

 row 31  merging / merge_verified -> closing
   effects: [sync_main, install]
+  # the runner starts the close-out evidence writer after closeout.py install succeeds
```

- Row 31's effects do not change. Foreman's `install` step already starts the evidence writer on success, so a separate effect would start it twice. The row now says so.
- `scripts/check_factory.py` rejects any runner row that enters `writing_pr` without `start_pr_writer`, so the two rows cannot drift apart again.

## Evidence

Nothing to try by hand: runner table rows and their check.

- **Before:** `python3 -m unittest discover -s scripts -p test_check_factory.py -k every_row_entering_writing_pr` failed for `trying / presented`: `'start_pr_writer' not found in ['log_publish']`.

  **After:** the module passes (39 tests); `python3 scripts/check_factory.py` reports `factory: 11 stages, 9 workers, 0 errors`. A fixture lacking the effect now exits 1 with the row named.

- The parsed manifest differs from main only by the one added effect on row 22.

Not verified: a live foreman run of the `presented` case; foreman takes the row at a pin bump.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner

🤖 Generated with [Claude Code](https://claude.com/claude-code)
