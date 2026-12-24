## Summary

When credits run out, a coordinator no longer switches a build's model by hand. Before this, `resume` relaunched a build on its recorded model even when that model was marked limited, and `fallback` refused any build that had already stopped on the credit error. Both happened live on 2026-12-19.

```diff
 launch.py resume
+  recorded model marked limited → next model in the fallback order; logs a fallback event; same harness and session
 launch.py fallback
   live pi with an error → switch in place (now waits for a resume grant)
+  exited pi → find the session from pi's "To resume this session" hint;
+    its saved assistant response holds a limit error → wait for the resume grant, mark the model,
+    reopen the same session on the fallback model, send the continuation there
+    no matching session, or another error → "inspect stopped build" (as today)
```

Tickets: sk-0kq.8

## Evidence

- **Before:** `test_resume_skips_limited_model_and_logs_fallback` launched the Anthropic model. `test_fallback_resumes_finished_pi_build_on_credit_error` reproduced `inspect stopped build`.
- **After:** both pass. The CLI tests use fake Herdr and docket with temporary session and limit files. They show:
  - the same session continued in the new terminal, with the committed and uncommitted worktree intact
  - other errors and superseded errors refused
  - nothing opened, switched or sent while the grant is still waiting
- A probe on the installed Herdr showed a live `error` status becoming `null` on exit. That's why a stopped build's status can't be the evidence, and the saved session is.
- Gates at 51e3f6a: `scripts/check.py` and the dispatch suite on both Pythons all pass.

Not exercised: a real provider call or a live recovery. After sk-sj4 (PR 249) and sk-xr6.13 (PR 243) merge, the grant check and the fallback event call get rechecked at publish's merge. No Try it: it acts only on a credit failure.

## Merge Danger

**Door:** two-way

**Blast Radius:** model fallback

Only `resume` and `fallback` change. `restart` and the fallback order are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
