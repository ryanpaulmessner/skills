## Summary

docket-s1m (built, not installed) lets a hold point at an existing question or step instead of adding a second action. The wake-up check would have treated such a hold as a dependency on an unknown ticket and called it stale after an hour. This teaches it the new shapes; output is unchanged with the docket installed today.

```diff
 go-state.py  stale_holds
   hold waits on …
     owner                        → waiting
     an open ticket               → waiting
+    an open question or step id  → waiting (no ticket lookup in other repos)
+    an answered/done ask, still held after an hour → stale
     nothing, or a closed ticket, after an hour     → stale
+  hold carrying docket's `other_open_ask` (it duplicates another ask)
+    → stale at once, with the duplicate's id, so the coordinator releases it

 tickets SKILL.md
+  Beside an existing ask, use only `--waits-on <question-id|step-id>`.
```

## Try it

After merge, from the main checkout:

```sh
python3 skills/dispatch/scripts/go-state.py
```

Expect the same keys and values as before the merge. The new cases only appear once docket-s1m is installed.

## Evidence

- **Before:** a hold linked to a question made the check read another repo's ticket list for an id that is not a ticket; a duplicate owner hold was not reported.
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 191 tests, OK (rerun by the coordinator). Covers a hold linked to an open question and to an open step (waiting, its report not re-listed), a link to an answered question after an hour (stale), a duplicate hold (stale at age zero with the ask named), and today's hold shapes unchanged.
- Main's script and this branch's script, run back to back from the main checkout against the installed docket, printed identical JSON.
- `python3 scripts/check.py` → 68 skills, 0 errors. `skills/tickets/SKILL.md` is 7,161 bytes; dispatch `SKILL.md` untouched.

**Not verified:** a live run against docket-s1m, which is not installed. Field names come from its build report.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Question and step ids are recognised by their shape (`<prefix>-q-…`, `<prefix>-s-…`) when docket gives no other hint; a ticket id of that shape would be read as an ask. Docket's `other_open_ask` can also mark holds that wait on a ticket; those are surfaced too, and the coordinator decides whether to release.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
