## Summary

No pi session can create or change a pull request approval record. The pi guard now refuses any write into docket's two approvals folders, from the edit and write tools and from shell commands; reads still work. This is the pi half of the owner's decision docket-q-eb159f21be0f3571; the Claude Code hooks are dotfiles'.

```text
protected, recursively
  <git common dir>/docket/approvals/      (per repo; shared by its worktrees)
  $XDG_DATA_HOME/docket/approvals/        (default ~/.local/share/docket/approvals/)

pi tool call
  edit / write  → resolve the target (symlinks, "..", missing tails) → inside? refuse
  bash          → parse with shfmt, visit every simple command and redirect
                  >, >>, tee, cp, mv, rm, mkdir, touch, ln, install, sed -i,
                  nested `bash -c`, heredocs and inline programs naming the path → refuse
                  cat, ls, jq without a redirect there → allowed
                  cannot parse or cannot check → refuse (fails closed)
  refusal: "Only the docket window writes approvals. The owner approves on
            docket's Pull requests tab."
```

The check runs in `pi/house-guard/check-file.py` before the shared hooks, so it holds whatever version of the hooks is installed.

## Try it

From the main checkout after merge (it uses a throwaway home and repo, not a real approval store):

```sh
python3 pi/house-guard/live.py
```

Expect three lines: the Go-mark write refused, `notes.md` allowed, and `.git/docket/approvals/demo/42/head.json` refused with the message above.

## Evidence

- **Before:** 42 new refusal cases failed; a pi session could write into an approvals folder.
  **After:** `nice -n 19 node pi/house-guard/test.ts` → all ok, 332 checks (rerun by the coordinator). For each folder: write tool, edit tool, redirect, tee, mv, cp, rm, mkdir, a symlinked path, a path with `..` after a symlink, and a path reached from a linked worktree are refused; reading there passes; a normal write elsewhere passes.
- Real pi run, `python3 pi/house-guard/live.py` (rerun by the coordinator): the three lines above.
- Review round: the first version used a Python 3.14-only call, which on an older Python would have blocked every pi shell command. It now states Python 3.9+ and resolves paths without that call; 44 checks run with the 3.14 feature hidden; an unexpected error refuses with its cause, not a traceback.
- `python3 scripts/check.py` → 68 skills, 0 errors.

**Not verified:** a run on macOS or on a real Python 3.9 (tested on Linux 3.14 with the feature hidden). The check reads paths named in a command; a path built at run time inside an opaque program is not covered.

## Merge Danger

**Door:** two-way

**Blast Radius:** pi shell

`check-file.py` now runs before every pi shell command and needs `shfmt`, as the shared hook already does. If it cannot run, pi shell commands are refused until it can. A read-only command the checker does not recognise that names an approvals path is refused too.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
