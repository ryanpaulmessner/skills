## Summary

One command brings a coordinator's main checkout level with the remote after a merge, keeping the records it wrote locally.

```text
sync-main.py [repo-path] [--dry-run]
  refuse unless: main checkout, default branch, no merge in progress
  fetch origin <default>
  for each local change under tickets/, questions/, builds/ (not builds/*/evidence/)
    identical to the merged copy -> dropped
    differs                      -> kept (the local, newer copy wins)
    deleted or renamed by the merge, staged overlap, anything outside those folders that blocks -> refuse, nothing changed
  fast-forward; verify HEAD and record bytes
  any failure after the save -> restore the pre-run state
  exit 0 synced or already level · 2 refused · 1 failed and restored
```

Never uses stash, `reset --hard` or `clean`. Other local changes that do not block, such as `.claude/settings.json`, are left untouched. dispatch Close out step 7 names the command.

Also carries the coordinator's pending records.

## Try it

From the main checkout after any merge (safe to run now; it prints the plan and changes nothing):

```sh
python3 skills/dispatch/scripts/sync-main.py . --dry-run
```

You should see `already level <sha>`, or one `dropped`/`kept` line per record and `would sync <sha>`.

## Evidence

- **Before:** `git pull` fails here (rebase setting, an unowned modified settings file) and untracked records block the fast-forward. The coordinator's hand-rolled loop left the checkout half-synced twice today: tickets vanished and docket announced closed tickets as ready.
  **After, real use by the coordinator right after pull request 40 merged:** dry run, then the real run, printed 16 `dropped` lines and 2 `kept` (a new report and a newly answered question), then `synced 7af0e55`; `git status` showed only those two kept files plus the untouched settings file, and `docket check` was valid.
- 13 tests in temporary repos, each seen failing first: identical untracked file blocks a plain merge and is dropped; newer answer survives; already level; unmanaged blocking path refuses with nothing changed; injected failure after the fast-forward restores; dry run changes nothing; remote rename refuses.
- Review found and fixed a Critical case: rollback used to delete a file that arrived during the run (a late answer); a test now injects one and it survives.
- `python3 -m unittest discover -s skills/dispatch/scripts` and `python3 scripts/check.py` pass on the merged branch.

**Not verified:** not crash recovery: a power loss or kill mid-run is not covered, nor two Git operations at once. If rollback itself fails, the backup folder is kept and named. How records reach main is a separate choice put to the owner.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

It moves and deletes files in a main checkout, limited to three folders, and only copies that are byte-identical to what the merge brings.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
