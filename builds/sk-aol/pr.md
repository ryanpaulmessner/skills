## Summary

A ticket that answers "Specified" under Visual change, with the owner's own words quoted, builds without a mockup round.

```diff
 launch.py   ## Design line for each build ticket
   TICKET QUESTION PROPOSAL OPTION          # design label: a picked option, as before
   None: nothing a user sees changes        # refused for a specified ticket
+  Specified: the owner described the look  # accepted only when docket says visual: specified
+    > the owner's quote, copied from docket into the brief at start

 closeout.py publish, for a specified build
+  requires the Visual change lines and at least one before and after row per specified ticket
+  in builds/<primary>/evidence/manifest.json; asks for no question, proposal or option
```

- `Specified` is refused for a plain or design-labelled ticket. The design round and pick are unchanged.
- `--self --design specified` covers a coordinator's own change.

## Evidence

- Real docket in a scratch repository with temporary home and config folders: `docket show` returned `"visual":"specified","visual_quote":"Align left.\nKeep it blue."`, and docket's loop reader accepted the new Design line.
- Command-line tests with fakes shaped from that reply: `None` refused for a specified ticket; `Specified` refused elsewhere; the multi-line quote lands in the brief and is refreshed on a round; publish refuses without a manifest row or without the Visual change lines, and passes with pinned pictures; existing design-pick tests unchanged.
- `python3 scripts/check.py`: 68 skills, 0 errors. `python3 -m unittest discover -s skills/dispatch/scripts`: 369 tests pass, also under Python 3.9.

**Not verified:** that a Go-marked specified ticket appears in the queue as an ordinary unclaimed ticket. That is stated by the docket coordinator and asserted by docket's own test (`work_approval.rs`, `short_form_repair_and_visual_pickup`), not observed here: it needs an owner approval. The first real specified ticket shows it.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Only tickets that answer "Specified" take the new path; every other launch and publish is unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
