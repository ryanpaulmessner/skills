## Summary

When a recovery agent hands a held build to the owner, its result now names the docket question or step it filed. Before, an `owner` result carried only prose, so the factory runner could not tell which ask a hold was waiting on, or when that ask had been answered (runner rows 38 and 39).

```diff
 validate_result.py recovery RESULT
-{"outcome":"owner","reason":"…","evidence":"…"}
+{"outcome":"owner","reason":"…","evidence":"…","waits_on":"sk-q-0123456789abcdef"}
```

- `waits_on` is required for `owner` and must look like a docket question or step ID (`<prefix>-q-…` or `<prefix>-s-…`, 16 hex digits). The validator checks the form only; the runner checks that the ask exists, belongs to the ticket and is resolved.
- The recovery worker file tells the worker to write the exact ID it filed.
- Rows 38 and 39 in the spec and `factory.yaml` now say which ID the runner waits on and what it must verify before it treats the hold as cleared. Events, transitions and effect names are unchanged.
- `resume`, `abandon`, verdict and answerer results are unchanged.

Deliberately not done: a typed owner abandonment for row 34. Dispatch gives the owner an exact phrase for resume but none for abandon, and docket has no owner-authored abandonment record, so nothing was inferred from free text. A test now holds that `abandon <ticket>` stays an ordinary instruction. The docket change needed is in the build report.

## Evidence

Nothing to try by hand: a worker result format and its validator.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py -k owner_recovery_requires_ask_id` failed `0 != 1`: an `owner` result with the ID only in prose was accepted. `-k malformed_recovery_ask_ids` failed all seven cases the same way.

  **After:** the module passes (12 tests): exact round-trips for a question ID and a step ID, malformed IDs refused with no output, other outcomes unchanged.

- `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py -k instruction`: 2 tests, OK.

Not verified: a real ask being matched to a hold across a runner restart; that is foreman's adapter. An `owner` result without `waits_on` is now refused, so foreman takes the worker file and validator together at one pin bump.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner

🤖 Generated with [Claude Code](https://claude.com/claude-code)
