## Summary

`closeout.py retire --keep … --waits-on <ticket>` now accepts an open ticket in another repo that docket is configured for, as `docket hold` already does. Before, it looked the ticket up only in the current checkout and refused with "ticket not found".

```diff
 check_retire, --waits-on <ticket>
-  docket show <ticket> --json          (current checkout only)
+  docket show <ticket> --json          current checkout first,
+                                       then each other repo in docket's config
   not found anywhere   → refused: ticket not found
   found but closed     → refused: <ticket> is closed
   found and open       → hold recorded
```

## Evidence

- **Before:** `closeout.py retire sk-1el --keep … --waits-on docket-nf6` → `refused at check_retire … ticket not found` (seen on main on 2026-12-14). New test `test_keep_waits_on_ticket_in_another_configured_repo` failed.
  **After:** the test passes: a ticket in a second configured repo is accepted and the hold is recorded; a closed one there is refused as closed; a repo not in the config is never searched; an unknown ticket is still refused.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 213 tests OK; `python3 scripts/check.py` → 0 errors.

**Not verified:** a live retire against a real ticket in another repo; the next keep-open on a docket ticket will be the first.

## Merge Danger

**Door:** two-way

**Blast Radius:** retire

Only the lookup for `--waits-on` changes; every other retire path is untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
