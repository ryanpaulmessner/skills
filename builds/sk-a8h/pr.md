## Summary

A finished research ticket goes to the owner for review instead of being closed. Dispatch and wayfinder follow docket's research review (docket PR 411).

```diff
 research close-out (closeout.md, wayfinder, research, tickets skills)
-  docket close <id>
+  docket review report <id> --note <path>…    # then stop; docket closes it when the owner accepts
 send back   → fix round; the build reads each comment with docket question show
 accept      → wake line "[docket] <id>: the owner accepted the results · <next>" → act on file tickets | discuss | park
 follow-ups  → --discovered-from <id>, citing note#section
```

Tickets: sk-a8h

## Evidence

- A probe in a scratch docket: `docket review report` opened a review question and left the ticket open. `docket close` then refused, with "it closes when the owner accepts its results".
- Docket's source at PR 411 matches the docs: Accept closes the ticket and sends the accepted line with its next step, and Send back delivers comments to the build.
- Every research close path in skills was checked: wayfinder's Resolution row and step 4, and closeout step 8.
- `scripts/check.py`: 0 errors. The dispatch suites pass on both Pythons.

No Try it until the next research ticket finishes. Follow-ups are sk-1fi (retire without closing) and sk-tyn (go-state after a send-back).

## Merge Danger

**Door:** two-way

**Blast Radius:** research tickets

Docs only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
