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

**Door:** two-way

Reverting restores reminders; Docket tolerates the added lines.

**Blast Radius:** small

A failed publish after acceptance no longer prompts another review of that path. A new round uses a different path.

**Not verified:** the real turn-end hook (`stalled-go.py`) on a live publish; it reads go-state.py's output, unchanged in shape.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
