## Summary

When `tight-spec` sizes a project in a docket repo, it now opens a `Spec:` decision ticket first. Interview questions you'll answer later go on that ticket. On approval, `to-tickets` turns the ticket into the epic.

```diff
 tight-spec
   HARD-GATE: no build tickets before approval
+    except the one project spec ticket
   §2 Restate and size (project, docket repo):
+    docket new "Spec: <title>" --type decision   # seven approval parts, names the draft spec path
   §3 Interview:
+    live chat answers need no record
+    questions answered later → ask.py question <spec-id> --kind text, one round per record
   §5 Hand off: pass the spec ticket ID to to-tickets
 to-tickets
+  §0 on approval: docket update <spec-id> --type epic [--title …]; build tickets --parent <spec-id>
+  §6 confirm it's the open epic with every build ticket as its child; nothing closed
 tickets
+  Owner asks: --kind text for open-ended or multi-question rounds
```

Small-change specs still open no ticket until approval.

Tickets: sk-8uy

## Evidence

Nothing to try by hand until the next project spec.

- **Before:** with the old text, none of 5 Sonnet sessions opened a spec ticket. All 5 cited the hard gate, then had no ticket to hang a docket question on (t2sr, t2ss, t2st, t2sv and t2sw).
  **After:** 5/5 opened one `Spec:` decision ticket with all seven parts, put the later question on it with `ask.py question`, asked the live question in chat, and opened no build tickets (t2sy, t2sz, t2t0, t2t1 and t2t2).
- **Hand-back (round 2):** 5/5 sessions ran `docket update app-42 --type epic` and filed the slices with `--parent app-42`. None closed the spec ticket or made a second epic (t2tv, t2tw, t2tx, t2ty and t2tz). docket-chat did the same with sk-xr6 on 2026-12-18.
- Gates: `python3 scripts/check.py` (0 errors, always-on budget unchanged at 2469/2500), and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Skill text only. Project specs in docket repos gain one ticket at sizing time.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
