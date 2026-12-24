## Summary

Publish and retire take over four pieces of hand work around a pull request.

```diff
 closeout.py publish <ticket>
   merge main, commit documents
+    the ticket file and every managed file under builds/<ticket>/ go on the change's branch
+    any closed ticket file that differs from main rides along ("Carrying closed ticket: <id>")
+    committed copies have the home folder replaced by ~ ; local copies are untouched
   run gates
+  builds/<ticket>/evidence/manifest.json present?
+    push the listed pictures to pr-assets, verify them at the pinned commit
+    insert the Change / Before / After table (and extra pictures) under Evidence
   push, open the pull request
+  hold the ticket on the pull request URL (an unrelated hold is left alone)

 closeout.py retire <ticket>
   sync main, verify merged
+  release the hold on the merged pull request
   close or keep the ticket          # commits nothing; the next publish carries the close note

 sync-main.py
+  a local record that equals the merged copy once its home folder is scrubbed counts as published and is dropped

 go-state.py
+  a ticket whose publish is running (it holds .git/dispatch-publish-<ticket>.lock) is not listed as unreported
```

- **No more records-only pull requests for ordinary work.** `closeout.py records` stays for records with nothing to ride on.
- **Pictures:** the coordinator writes a manifest (`[{"change":"<ticket>/<name>","before":"old.png" or "new","after":"new.png","extra":[…]}]`) and prose; the table is built. With no manifest, publish behaves as before. For design builds the manifest keys must match the selected option's changes.
- `loop_record.py` expands a leading `~/` in Worktree, Brief and Report on read, so a merged, scrubbed loop record still works for a later launch.

## Evidence

- Command-line tests against scratch repositories with local bare remotes: records on the branch with `~`, sync after merge prints only `dropped` lines; a later publish carries a ticket closed since; a two-row manifest with an extra picture and a `new` cell posts the table pinned to the pushed pr-assets commit; a missing selected key refuses; a gate failure pushes no pictures; publish sets the hold, retire releases it after merge, an unrelated hold survives; `go-state.py` run inside a gate lists only the other ticket, and both after the gate fails.
- Real docket in a scratch repository with temporary home and config folders: `docket hold --waits-on <pull request URL>` is accepted, listed under the ticket, and released.
- `python3 scripts/check.py`: 68 skills, 0 errors. `python3 -m unittest discover -s skills/dispatch/scripts`: 360 tests pass, also under Python 3.9.

**Not verified:** a real publish with this code. It first runs for the pull request after this one; pictures on real GitHub (rendering, the pr-assets push) first run in docket. The scrub covers the home folder only; any other local path in a ticket or brief is still stopped by the commit guard, not rewritten.

## Merge Danger

**Door:** two-way

**Blast Radius:** large

Every coordinator in every repo publishes and retires through these scripts. From the next publish on, ticket files and briefs are committed with the code and so become public in public repos at publish time, not at a later records pull request. If publish misbehaves, a coordinator cannot open pull requests until it is reverted; the revert is one pull request made with the previous commit's script.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
