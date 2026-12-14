## Summary

`devserve up` finds the app's folder from anywhere in a worktree, and a failed setup says which step failed.

```text
devserve up, from a folder in a worktree of a repo with registered apps
  inside a registered app's subfolder        -> that app, as before
  worktree root or elsewhere, one app in repo -> <worktree>/<registered subpath> is the working directory
  several apps in the repo, inside none       -> refuse, listing their folders
  no registered app                           -> refuse, naming the registered paths
  the preview's unit, database and row are the same from the root and from the app folder

setup failure
-  "preview setup failed; check commands and database access"
+  "<step> failed" for create database | migrate | seed | start, with that step's output;
+  database URL, PG password and env_file values replaced by ***
+  if dropping the database also fails, both messages are shown; the first step is not lost
```

The dispatch brief template's browser-check line now says devserve finds the app folder from anywhere in the worktree.

## Try it

Nothing to run by hand in this repo. The We Go Next coordinator's next build starting a preview from its worktree root is the ticket's last acceptance line.

## Evidence

- **Before:** a build ran `devserve up` from a worktree root of We Go Next, whose app is registered at a subfolder; migrate ran in the root and failed with only "preview setup failed; check commands and database access". Reproduced as a failing test in a linked-worktree fixture; the start log also exposed planted secret values.
  **After:** six new tests pass: root and app folder share one preview; the two refusals name the folders; each of the four steps is named; planted secrets are absent from output and logs; a rollback failure keeps the migration message.
- All 52 devserve tests pass with the real integration suites switched on (`DEVSERVE_INTEGRATION=1`: real user systemd and local Postgres with stub apps, temporary config), run by the coordinator on the branch; none skipped. Afterwards no test unit or test database remained, and the two We Go Next previews that were running before were still running.
- `python3 scripts/check.py` and the dispatch script tests were rerun by `closeout.py publish` on the merged branch.

**Not verified:** not yet run by a real We Go Next build from a worktree root. Secrets that an app transforms before printing (for example a URL-encoded password) are not detected.

## Merge Danger

**Door:** two-way

**Blast Radius:** previews

The installed `devserve` is a link into this checkout, so every repo's previews use it once main is synced. `gc` keeps both the new app-folder identity and the old root identity, so previews started before the change are not collected.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
