## Summary

A build's report or question is no longer lost when its coordinator cannot receive it: the build keeps retrying, and the coordinator's wake-up check lists a report that never arrived.

```diff
 brief-template.md, Standing rules
-  a failed send does not erase the report: retain its path
+  if a report or question send is refused or fails, stay in the turn and retry the same plain
+  send every 3 minutes until delivered, up to 20 retries (one hour); never --force, which can
+  answer the coordinator's dialog; after an hour stop and say so locally, with the path

 go-state.py (run at every wake-up)
+  "unreported": [{id, report}]   always present, usually empty
+    listed when: the ticket is in progress, its current round's report file exists,
+    its build terminal is not working, and its branch has no open pull request
 dispatch SKILL.md, recovery.md
+  treat each unreported entry as a report message
```

## Evidence

- **Before:** on 2026-12-14 a dotfiles build's report send was refused (`t16s is blocked (question)`) and the build stopped; the work sat 90 minutes. Five fresh sessions given that refusal: 0 of 5 retried, all stopped at once.
  **After:** 5 of 5 retry without force and stay in the turn until delivery or 20 retries, then give the retained path.
- Probe against real Herdr with a harmless scratch program: a blocked target refuses with exit 9, kind `blocked`; `hc wait` and `send --wait` do not queue until it unblocks; the same plain send is delivered once the target is free; a working target accepts the send; a finished one refuses with exit 11.
- `go-state.py` tests failed first (`KeyError: 'unreported'`): an undelivered report is listed; a published one, a working build, an earlier round and a ticket without a loop are not. In the main checkout it printed an empty list.
- 158 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch. Dispatch SKILL.md is 9,769 of 9,800 bytes.

**Not verified:** no build has yet met a real refusal under the new rule; the sessions showed the decision, not an hour of retries. A report already delivered and under review is listed again at each wake-up until it is published.

## Merge Danger

**Door:** two-way

**Blast Radius:** builds

Builds launched after this merges carry the new rule; running builds keep the old brief. `go-state.py` gains a key and keeps its exit codes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
