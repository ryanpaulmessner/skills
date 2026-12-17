## Summary

Ryan marked sk-9ro.3 Go. Its status had been `in_progress` since October with no build, so `docket ready --go` left it out, no wake-up fired, and the coordinator answered his question about it without seeing the mark.

```diff
 at a wake-up, or when Ryan asks about a ticket
   docket ready --go --json
+  go-state.py                  # what the queue hides
+    stale_claims               # in_progress, no live terminal labelled ticket=<id>
+      reset to open yourself, with a note
+    go_outside_queue           # go mark on a blocked or deferred ticket
+      say what holds it and what you will do
+  go work no build can finish as written
+    one docket question with a recommendation
```

- `skills/dispatch/scripts/go-state.py` and its test: the check.
- `skills/dispatch/SKILL.md` ("Marks the queue hides") and `skills/orient/SKILL.md` (Frontier): where it runs and what to do with each row.
- Ticket records: lesson sk-ol2, sk-9ro.3 reset to open, and the owner question about its last check.

## Evidence

- **Before:** the incident state replayed in a scratch repo with the real `docket` and `hc` (sk-9ro.3 `in_progress`, owner go mark, no terminal): `docket ready --go --json` prints `[]`.
  **After:** `go-state.py` in the same repo prints sk-9ro.3 under `stale_claims` with `"go": true` and exits 3. In the live repo after the reset it prints two empty lists and exits 0, and `docket ready --go` lists sk-9ro.3.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 26 tests pass, 5 of them new (the incident, a claim with a live build, an unmarked stale claim, go on blocked and deferred tickets, Herdr unreadable gives exit 1).
- `python3 scripts/check.py`: 68 skills, ~2468/2500 tokens, 0 errors. `docket check`: valid.

**Not verified:** no fresh-agent runs compare the skill wording with and without the new paragraph. A go mark inherited from an epic was not exercised against the real docket; the script reads only a ticket's own mark, and a stale claim under a go-marked epic is still listed (with `go: false`).

## Merge Danger

**Door:** two-way

Skills are linked live from the main checkout, so the text reaches every coordinator on merge; a revert removes it.

**Blast Radius:** coordinators

Coordinators in docket repos will reset stale `in_progress` tickets without asking. A claim held by something that carries no `ticket=<id>` label (a person working by hand) would be listed as stale; the skill text asks for a check of other owners first.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
