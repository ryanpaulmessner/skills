## Summary

A build the coordinator prepared with `go --self` can now be handed to a builder on any harness or model, in place. Before, docket's six coordinator builds were stuck on the Antigravity quota because `start` and `restart` refused any `Author: coordinator` loop.

```diff
+launch.py brief <ticket> --from <fills> [--model <provider/model|agy:model>]
+  refuses: not --self · design round · existing report or brief · live terminal in the worktree
+  writes the brief (+ "## Worktree state": the coordinator's commits and edits exist; review first)
+  loop: Harness, Model, Brief, Report, Adopted HEAD; drops Author: coordinator
 launch.py start <ticket>
+  adopted build: HEAD must equal Adopted HEAD (not Base SHA); claimed building is fine
```

- **Why a new `brief` step and not `go --from`:** `go` needs `--name` and `--branch` again, and it would claim the ticket a second time. A failed `start` after `brief` can be retried as it is.
- **Unchanged:**
  - a plain `--self` loop still refuses `start` with `coordinator change: no build brief`;
  - `restart` stays for builds nobody has touched.

Tickets: sk-kq3

## Evidence

Nothing to try by hand right now. docket's six builds were hand-started before this landed, so the first real use is the next stalled `--self` build.

- **Before:** on 2026-12-18 `launch.py restart --model` and `start` refused six docket `--self` builds (`coordinator change: no build brief`).
  **After:**
  - `test_brief_turns_self_build_into_a_started_build_in_place`: a `--self` loop with one commit and one uncommitted edit starts as `pi --model anthropic/claude-haiku-5-5`. It runs in the same worktree, with `herdr.space` set to its build name, and HEAD, status and diff are unchanged.
  - `test_plain_self_build_still_refuses_start`
  - `test_brief_refuses_while_a_terminal_runs_in_the_worktree`
  - `test_brief_refuses_a_build_that_was_not_self`
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.
- **Not verified:** a live run against real `hc`, docket and Pi.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

A new subcommand, plus one branch in `start` for adopted loops. `loop.md` gains an `Adopted HEAD` line, which docket lists as `unknown`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
