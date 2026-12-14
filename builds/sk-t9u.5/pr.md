## Summary

A coordinator with nothing buildable no longer just reports that it is waiting. Its wake-up read names the state, and the skill tells it to file the work it has been missing and recommend what to approve next.

```text
go-state.py
  {"go_outside_queue": [...], "board": "empty" | "work"}
  exit 3 hidden Go marks > exit 4 board empty > exit 0; unknown reads exit 1
  empty = no unclaimed approved ticket and no ready unapproved one

dispatch, Go queue, "Next Go"
  on board: empty -> search open tickets, then docket new for each missing item:
    steps repeated by hand; legitimate actions a guard or tool refused;
    "Not verified" and remaining-work lines from reports closed since the last sweep
  one line per ticket to Ryan with which to approve first (only launching needs Go)
  nothing to file -> say so once and stop
```

`orient` recommends that sweep without filing anything itself. Also carries the coordinator's pending records, including the new epic sk-t9u and the briefs of its three running builds.

## Try it

From the skills checkout, once merged:

```sh
python3 skills/dispatch/scripts/go-state.py; echo exit=$?
```

You should see a `board` field. With three builds running and nothing else to pick up it prints `"board": "empty"` and `exit=4`; with a ready ticket nobody has picked up it prints `"work"` and `exit=0`. It reads only.

## Evidence

- **Before:** a merged-pull-request wake-up with every approved ticket held, no other open ticket, two "Not verified" lines in the day's reports and a close-out typed by hand all day: 0 of 5 fresh sessions filed anything; four said nothing was actionable (what this repo's coordinator did for two hours today).
  **After:** with the new text and the same prompt, 5 of 5 gave three `docket new` commands and a first pick.
- go-state tests failed first (no `board`; exit 0 instead of 4 for empty; a malformed ready answer exited 4 instead of 1) and pass: 36 dispatch script tests OK, rerun by the coordinator on the merged branch. `python3 scripts/check.py`: 0 errors.

**Not verified:** dry-run sessions, one scenario. Whether the sweep produces useful tickets rather than noise is not measured; the text says to search first and to stop when there is nothing.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Text every coordinator loads. A script that reads go-state's exit code must treat 4 as a state, not a failure; nothing in this repo does.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
