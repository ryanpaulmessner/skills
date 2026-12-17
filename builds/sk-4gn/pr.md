## Summary

Close-out can no longer park approved work under a prose reason. `closeout.py retire --keep` now needs one of three forms and files the owner's ask itself.

```diff
 retire <ticket> --keep '<reason>'
-  hold <ticket> --reason '<reason>'            # waits on nobody; sat for hours
+  exactly one of:
+    --step '<try this, see that>' [--copy CMD] [--then RESUME]
+        docket step create … ; hold --waits-on owner ; print step id
+    --question '<text>' [--option LABEL …]
+        docket question new (choice with options, else confirm) ; hold --waits-on owner ; print id
+    --waits-on <ticket>
+        refused if that ticket is closed, unknown, or the ticket itself
+  bare --keep, or two forms together → exit 2 before anything is created
```

A rerun after a failed hold reuses the ask it already created, so nothing is filed twice. `closeout.md` steps 5 and 8 name the forms.

## Try it

After merge, from the main checkout:

```sh
python3 skills/dispatch/scripts/closeout.py retire sk-4gn --keep trial
```

Expect one line, `refused: --keep requires exactly one of --step, --question or --waits-on; …`, and exit 2. Nothing is created or held.

The coordinator then retires this ticket with the real `--keep … --step` form: a step for sk-4gn should appear on docket's screen, and the ticket's hold should read "waits on owner".

## Evidence

- **Before:** bare `--keep` exited 0 and left a hold with no wait target; the new flags were unrecognised (13 failing tests).
  **After:** `python3 -m unittest discover -s skills/dispatch/scripts` → 165 tests, OK (rerun by the coordinator). Covers each form's record and hold, bare keep refused with no docket call, two forms refused, closed dependency refused, failed hold printing the created id, retry reusing it.
- `python3 scripts/check.py` → 68 skills, 0 errors.
- The refusal above, run by the coordinator in the build's worktree: exit 2.

**Not verified:** a real step on the owner's screen; that is the acceptance step after merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Any coordinator that still runs a bare `retire --keep '<reason>'` gets a refusal naming the three forms instead of a silent hold. `--close` is unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
