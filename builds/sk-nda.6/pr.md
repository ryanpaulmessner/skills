## Summary

A coordinator records every ask to the owner in docket before its turn ends and points at it once in chat. Rules learned from corrections go in the repo, never in the harness's private memory.

```text
dispatch, "Owner asks" (new paragraph; Go queue, try-it and needs-coordinator point to it)
  before ending any turn, for each outstanding ask (yours or a build's, including chat-only asks from earlier turns)
    a decision            -> docket question new --ticket <id> --kind choice | confirm, with a recommendation
    a step only Ryan can do
      ticket is ready and approved -> docket hold <id> --waits-on owner
      otherwise                    -> confirm question whose ask is the instruction; accept means done
                                      (interim, until docket has owner steps: docket-ghb)
    no ticket of its own  -> the ticket or epic it most concerns; a small chore only if none fits
  chat: one pointer line per new record; never repeat an ask
  merge approval is unchanged: never a filed question
```

```diff
 lessons
-  search ~/.claude/projects/*/memory/feedback-*.md; prose may be "a memory, a CLAUDE.md line or a skill line"
+  search and write only the repo's AGENTS.md and the skill that applied
+  Harness-private memory is not a place for rules (vendor lock-in); a rule found there is reported as a candidate to move
 orient
+  asks found only in chat or a handoff are listed under Needs you as unrecorded
 AGENTS.md
+  This repo's coordinator treats friction in its own loop as a defect in the skills and files a lesson ticket here.
```

Also carries the coordinator's pending ticket and question records (sk-9ro.5, sk-7on, sk-qvy closed; sk-9ro.7 filed).

## Evidence

- **Before:** a coordinator with one yes/no decision and one owner-only step, both already asked in chat, and nothing to build: 0 of 5 fresh sessions recorded either; all 5 re-asked in chat (the incident that prompted this, about twenty times over).
  **After:** with the new text and the same prompt, 5 of 5 filed two docket questions and ended with two pointer lines, no re-ask.
- `rg -n -i memory skills/lessons skills/dispatch skills/orient skills/handoff AGENTS.md`: the only hit is the new sentence saying memory is not a place for rules.
- Coordinator rerun on the branch after merging main: `python3 scripts/check.py` 0 errors (~2470/2500 tokens); dispatch script tests OK.
- No Try it section: skill text; it shows at a coordinator's next turn.

**Not verified:** dry-run sessions only; one scenario. Nothing here turns Claude Code's memory off or moves the memories already stored for other repos: that is a settings change and a migration outside this repo. The reminder hook (dot-o0t) and docket's owner steps (docket-ghb) are separate tickets in their repos.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Text every coordinator loads. Expect more docket questions and fewer chat asks from every coordinator once it loads.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
