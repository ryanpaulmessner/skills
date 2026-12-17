## Summary

docket-cl2 (not installed yet) reports builds whose turn ended, are blocked or errored. Today the wake-up check rejects those values and exits "state unknown". This makes it accept them and point the coordinator at the terminal. It works with the docket installed today and with docket-cl2.

```diff
 go-state.py
-  pickup outside unclaimed/building/held/waiting_on_you → exit 1
+  also accepts turn_ended, build_blocked, build_error (anything else still exits 1)
+  reads `docket stalled --json` (it checks open pull requests; `ready --go` is offline)
+    stopped kind, pull requests read      → needs_attention: [{id, kind, terminal}]
+    stopped kind, pull request read failed → skipped: [{id, kind, terminal, reason}]
+  either list makes the board "work"

 launch.py start <ticket>
+  pickup is one of the three → refused: "hc read <terminal> for the report,
+    question or error; no second build launched"

 SKILL.md / launch.md / orient
+  each needs_attention or skipped entry: read that terminal this turn and act;
+    for skipped also check the pull request yourself; never launch a second build
```

A ticket waiting on the owner, held on a ticket, or in review is not listed: docket puts those ahead of the stopped kinds, and the check takes its decision from `stalled`.

## Try it

After merge, from the main checkout:

```sh
python3 skills/dispatch/scripts/go-state.py
```

Expect the usual output plus `"needs_attention": []`. Nothing else changes until docket-cl2 is installed; the docket coordinator installs it once this is merged.

## Evidence

- **Before:** 15 failing go-state tests, including an unknown `build_error` pickup exiting 1; 4 failing launch tests.
  **After:** `python3 -m unittest discover -s skills/dispatch/scripts` → 164 tests, OK. Covers each kind listed with its terminal, review and owner waits overriding a stopped pickup, global and named pull request skips, an unknown pickup still exiting 1, today's docket output, and the launch refusal with its terminal fallback.
- Fresh sessions given a wake-up with one idle build: before, 0 of 5 read the terminal first; after, 5 of 5 ran `hc read` on it. None launched a build.
- Real run against today's docket from the main checkout: valid output with `needs_attention: []`.
- `python3 scripts/check.py` → 68 skills, 0 errors. `SKILL.md` is 9,728 of 9,800 bytes after tightening nearby wording; the report lists the rules kept.

**Not verified:** a live run against docket-cl2, which is not installed. The values and shapes come from its spec and tests.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

The check now makes one more docket call per wake-up. If `docket stalled --json` fails, the check exits 1 (unknown), as for any failed read. The match on docket's "Pull request read skipped." text depends on docket keeping that wording.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
