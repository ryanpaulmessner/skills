## Summary

Dispatch now follows the factory. The scripts write each build's stage log themselves, and the stage order and gates live only in `factory/factory.yaml`.

| Command | Logs |
| --- | --- |
| `go` / `prepare` | `select`, `prepare` |
| `start` (confirmed), `restart` | `build` (or `design` for a design round); `restart` logs a `recovery` event first |
| `round` | `review → correct` (or `correct`, or `review → build` after a send-back) |
| `resume`, `fallback`, `hold-limit` | `recovery`, `fallback` or `hold` event; the stage doesn't change |
| `closeout.py publish` | after the gates pass: `review → publish` (+ `try-it` if visible), then `merge-approval` once the PR opens |
| `approved` | `merge-approval → integrate` |
| `retire` | `integrate → close-out`, then `close-out → end`. An unchanged build logs `→ end` |

- **Where it's defined:** which procedure logs which stage is one table in `launch.py`. Whether a step is allowed comes only from the factory.
- **Failures:**
  - A failed log write warns with the command to rerun, and never fails the procedure.
  - Builds that have no log yet are skipped.
- **Records:** on Ryan's option A (sk-q-a6e68417addc7979), `publish` no longer carries `loop.md`. The log stays local and rides the existing records PR (closeout.md step 9), so there's no new Approve.
- **`loop_record.py`:**
  - A later build of the same ticket keeps the earlier log lines, and a stage after `end` starts from `start`.
  - A half-written stage change can be retried.
- **Prose:** `SKILL.md` gains a Factory section: follow the current stage's `prompt`. The coordinator logs by hand only what no script sees, and never sets `docket stage` itself. `rg` for the old stage list hits only `factory/`, apart from the spec and that one `launch.py` table.

- **Merge with sk-69t (coordinator):** a fix round's stage is logged only once the round is committed, meaning once it's sent or launched. sk-69t's rollback restores `loop.md` byte for byte on an earlier refusal, so logging first would drop the entry after docket's stage had already moved. The round tests from both changes pass.

Tickets: sk-xr6.4

## Evidence

Nothing to try by hand. The end-to-end check is the next real skills build, and the ticket stays open until its log shows the full flow: `start → select → prepare → build`, review and correct rounds, `publish → merge-approval → integrate → close-out → end`. Every entry has to be allowed, and docket's stage has to read `end`.

- **Before:** the stage order and gate prose lived in the dispatch docs, and nothing recorded stages.
  **After:**
  - `test_launch.py`: 11 new tests (go, design round, `--self`, fix rounds, restart, resume, fallback, hold-limit, a failed log write, prepare after `end`, design → build).
  - `test_closeout.py` `FactoryStageTest`: 8 new tests (publish, the build PR without `loop.md`, a failed gate, approved, retire, the records PR carrying the log, an abandoned build, a design-round retire).
  - `test_loop_record.py`: 3 new tests.

  Each one failed first.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.
- **Not verified:** logging against real docket and `hc` during a live build. That's the end-to-end check above.

## Merge Danger

**Door:** two-way

**Blast Radius:** every build

Every build from now on writes a stage log and sets docket's stage. The build's PR no longer carries `loop.md`.

Residual risks:
- Rerunning `publish` on an open PR at an unchanged head logs an extra `merge-approval → review → publish` loop.
- A retire that stops before `end` makes the next prepare log `close-out → select` as off-graph. The warning prints the fix.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
