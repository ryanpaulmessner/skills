## Summary

```text
publish checks pass → record Reviewed once for this report → merge, gate, push
turn end → skip the reviewed path; list a new round’s report again
```

`go-state.py` filters both Docket’s board and legacy results in `emit()`. The installed Docket supplies the board directly, bypassing `unreported()`.

## Evidence

- **Before:** `test_review_survives_failed_push_until_next_round` returned `x-1/report.md` after the remote rejected the push. **After:** a missing gate leaves it listed, two rejected pushes leave it hidden with one review line, and `launch.py round` followed by a new report lists `report-r2.md`.
- `test_legacy_board_skips_only_exact_current_review` skips the reviewed stopped build but keeps a near-match listed.
- In a scratch Git repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME, `docket doc show loop x-1 --json` exited 0 and preserved both Reviewed lines in `unknown` (lines 7 and 8).
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 441 tests in 256.949s, OK.
- No interactive preview: this is a turn-end check tested through the dispatch CLIs with a local Git remote.

## Merge Danger

**Door:** Two-way. Reverting restores reminders; Docket tolerates the added lines.

**Blast Radius:** Dispatch. A failed publish after acceptance no longer prompts another review of that path. A new round uses a different path.

## Review notes

Reviewed `0d0b005a41e72d93a7fff5e0cc75eb4f7761b325...66289b834030394c056f7aeaab162f0d7c843fb7`.

- Standards: no findings. Uses the existing publish phase, loop lock and launch note writer.
- Spec: no findings. Coordinator approved filtering both board paths in `emit()`; no hook changes.
- Risk: no open findings. A separate CLI probe holding the loop lock returned `refused at check_publish` and verified the loop stayed byte-identical. Docket accepted repeated lines; the retry and round tests prove path isolation.
- Not verified: live GitHub publication or the real turn-end hook; tests used fakes. No child terminals started. Main-checkout `docket check` returned valid with an unrelated warning for sk-s2a (claimed, nothing running).
