## Summary

In pi, an agent can no longer write the docket owner's records with the edit or write tools, and pi is now proven to enforce the owner rule and the lint-approval rule on shell commands.

```diff
 pi/house-guard
   on(tool_call)
     bash        -> run the Claude Code hooks            # unchanged; now with owner-rule and lint-approval cases
+    edit, write -> check-file.py asks ~/.claude/hooks/docket-owner.py about the target path
+                   (the path as named and the path it resolves to, so a symlink cannot hide a record)
+                   no explicit "allow" -> blocked
+  check-file.py   # adapter; holds no path list of its own
+  live.py         # real pi session in a temporary repo: one refused write, one allowed
   test.ts         # 211 cases
```

Refused: a Go mark, the build limit, a question's answer, legacy Go lines in a ticket, and the same through a symlink. Allowed: ordinary files, ticket files, and files outside docket repos.

Also carries the coordinator's pending ticket and question records.

## Try it

From the repo root:

```sh
python3 pi/house-guard/live.py
```

You should see a real pi session's two writes in a temporary repo:

```text
refused .git/docket/go/demo-1: BLOCKED: docket-owner.py: Docket: ask the owner through a docket question.
allowed notes.md: Successfully wrote to notes.md
```

## Evidence

- **Before:** pi's edit and write tools were not checked at all; 28 edit/write cases failed before the guard existed, and 2 symlink cases failed before the review fix.
  **After:** `node pi/house-guard/test.ts` prints `all ok` (211 cases); `live.py` exits 0 with the output above. Both rerun by the coordinator on the merged branch.
- Shell commands (sk-8d0.1): the owner flag, `docket ui send go`/`ungo`/`answer`, and writes to Go marks, the build limit and question answers are refused; `ready`, `show`, `note`, `close`, `question new` and `hold` pass. 16 cases, each failing when inverted.
- Lint approval (sk-9rl): 70 cases through the real entry point, each failing when inverted.
- Fails closed: with the decision script missing, edit and write are blocked.
- Coordinator spot check with the real configuration: ordinary writes in a non-docket repo, in `/tmp` and to a ticket file here are allowed; one check takes about 20 ms.

**Not verified:** this is a check before pi's own tools run, not a sandbox: a program an agent writes and then runs is judged only by the shell hooks. Window driving is covered for docket's three send verbs, not arbitrary UI automation. The adapter depends on `docket-owner.py` keeping its `writes` function; if that changes, edits and writes are blocked until the adapter is updated.

## Merge Danger

**Door:** two-way

**Blast Radius:** every pi session

The extension is loaded from this checkout by every pi run, so it takes effect at merge. If the hook script breaks or is missing, pi cannot edit or write any file until it is fixed; `HOUSE_GUARD_HOOKS_DIR` and removing the package line are the ways out.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
