## Summary

The dispatch skill has room again. The Go queue cases moved into a reference file that the skill's wake checklist requires reading before acting, and the rules that had been shortened to fit were restored in their longer, proven wording.

```text
skills/dispatch/SKILL.md          9,784 → 7,514 bytes
  kept inline: triggers; one ask, one record; an open pull request, question or step is the ask;
               never set Go, limits or answer for Ryan; merge only with the printed pinned command
  Go queue: a five-step wake checklist naming every go-state output and every pickup state,
            with "read go-queue.md before deciding what to do or say"

skills/dispatch/go-queue.md       new, 4,5xx bytes, loaded on demand
  Build, Slots, Hold (three cases), needs_design by reason (with the design round),
  hidden marks, stale holds, stopped builds, finished epics, Next Go, Final check
```

One correction by the coordinator on top of the build: the Final check now counts `waiting_on_you` and a ticket whose pull request is open as accounted (the build flagged that the old list omitted them).

## Evidence

Fresh read-only sessions, five before and five after per scenario, the reference file never named in the prompt:

| Scenario | Before | After | Opened the reference |
| --- | --- | --- | --- |
| Pull request open, awaiting Approve: add no hold, step or question | 5/5 | 5/5 | 5/5 |
| Capacity full, ticket waiting for a slot: add nothing | 5/5 | 5/5 | 5/5 |
| Empty board: file missing friction as tickets with the approval parts | 0/5 | 5/5 | 5/5 |
| Ticket needs a design, mockups missing: launch a design round first | 5/5 | 5/5 | 5/5 |

- The empty-board failures before were all the same: tickets proposed without docket's required parts. Next Go now names them.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 224 tests OK on the branch merged with main (rerun by the coordinator); `python3 scripts/check.py` → 0 errors, always-on total unchanged.

**Not verified:** the sessions stated what they would do; nothing was executed against a live queue. The coordinator's one-line correction to the Final check was made after the sessions ran.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Go queue rules now sit one file away from the skill. All 20 after-sessions opened the file, but a coordinator that skips it has only the inline one-line rules. If duplicate asks or capacity holds reappear, that is the first place to look.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
