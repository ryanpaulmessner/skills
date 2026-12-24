## Summary

While a Go ticket waits for a slot, the coordinator prepares it in full: worktree, filled brief, and `launch.py go` stopping at `limit reached`. When docket grants the slot, the coordinator only runs `launch.py start`. It starts on the `[docket] Slot granted` notice or a matching `granted` entry, even when a `ready` notice names another ticket or the pickup still says `waiting_for_slot`. `go-state.py` marks prepared waits.

```diff
 go-queue.md, launch.md, SKILL.md wake table
+  waiting for a slot → launch.py go now (stops at limit reached; keep the brief and worktree; no hold, no owner step)
+  [docket] Slot granted: <ticket>, or a granted entry in docket capacity --json → launch.py start <ticket>
-  start when the ticket is unclaimed and in next
 go-state.py
+  slot-wait rows: "prepared": true when the brief is filled and the worktree exists (additive; board and exit unchanged)
```

Tickets: sk-qpu

## Evidence

- Fresh read-only coordinator drills on `openai-codex/gpt-6.2-sol`, 5 sessions each:
  - **before:** 0/5 chose prepare-then-start. All of them put off the worktree and wouldn't start on the grant while the pickup said `waiting_for_slot`.
  - **after:** 5/5 ran `go` on the first wake, then only `start demo-7`, despite a `ready: demo-8` notice. None added a hold.
- Scratch CLI: the real `launch.py go` stopped at `limit reached` after creating the worktree and brief, without `hc run`. A later `start` alone launched the build.
- `test_go_state.py`: 50 tests pass. The new field failed before the change, on both docket paths.
- Round 2 changed the start wording from "in `next`" to the grant, to match sk-sj4 (PR 249). Its `launch.md` and `go-queue.md` edits overlap this PR, so whichever merges second takes a small doc merge.
- Gates at 09c4d9f: `scripts/check.py` and the dispatch suite on both Pythons all pass.

No Try it: the next Go wake shows it.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinator wakes

Docs, plus one additive JSON field.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
