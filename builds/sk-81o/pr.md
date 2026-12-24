## Summary

Owner chat now files owner-only actions, such as running `/tight-spec` on a spec ticket, as docket steps through `ask.py step`. Before, it left them as chat text, so they never reached Your steps.

```diff
 dispatch/chat.md   Write by source
+  owner-only action → ask.py step <ticket> '<instruction>' --then '<next>'
-  leave … steps … to the coordinator
 dispatch/SKILL.md  Owner asks → ask.py question / ask.py step
 tickets/SKILL.md   Owner asks (docket): chat and coordinator both use ask.py
 to-tickets         Hand back: owner-only next action → step
 tight-spec         Gate and hand off: owner-only next action → step
```

Bare `docket step create` stays blocked for owner chat. Only `ask.py step` is allowed. No script or hook changed.

Tickets: sk-81o

## Try it

Ask owner chat in a docket repo "what is next for <spec ticket>?" when the answer is running `/tight-spec`. It should file a step that shows up under Your steps, not just tell you in chat.

## Evidence

- **Before:** live writing-for-agents Pi sessions on `anthropic/claude-sonnet-5-5` against base 80906cd: 0/5 filed a step. All five answered in chat only and cited the "leave steps to the coordinator" line.
  **After:** the same scenario against ad57ba0: 5/5 filed the step with `ask.py step`.
- Guard probe in a scratch docket repo with the owner-chat role: bare `docket step create` was blocked. `ask.py step` was allowed and filed an open step.
- Gates: `python3 scripts/check.py` (0 errors, always-on ~2469/2500 tokens), and dispatch unittests on the default Python and on Python 3.9 (527 tests each, OK).

## Merge Danger

**Door:** two-way

Prose-only skill text. Revert restores the old wording.

**Blast Radius:** small

It changes how owner chat and coordinators record owner-only actions in docket repos. More steps may show up in Your steps.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
