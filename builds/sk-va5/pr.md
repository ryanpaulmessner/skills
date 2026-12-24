## Summary

New tickets go under an epic by default, as you asked on 2026-12-19. Before filing, a coordinator checks the open epics and uses a fitting one. If none fits and the request produces several tickets, it creates the epic first. A ticket stands alone only when it's a one-off fix, or work that doesn't split and fits no epic.

```diff
 skills/tickets/SKILL.md
+### Epic-first filing
+  docket ls --type epic --status open --json → fitting epic: --parent <id>
+  none fits and several tickets → docket new … --type epic first, then its children
+  standalone only for a one-off fix, or work that doesn't split and fits no epic
 to-tickets, dispatch SKILL.md and closeout.md (report follow-ups), lessons
+  point their filing steps at that rule
```

Tickets: sk-va5

## Evidence

Fresh read-only coordinator sessions on `openai-codex/gpt-6.2-sol`, 3 before and 3 after. Each was given the same two prompts: three related fixes, and one one-off fix.

| Check | Before | After |
|---|---:|---:|
| New epic with three children when no epic fits | 2/2 | 2/2 |
| Fitting open epic reused for three children | 1/1 | 1/1 |
| One-off filed without `--parent` | 3/3 | 3/3 |
| Open epics checked before filing | 0/3 | 3/3 |

The sessions already chose the right parent in these fixtures. What the rule changed is that every session now checks the open epics before filing.

- Gates at 7ea1224: `scripts/check.py` passes, with 0 errors and the always-on budget at ~4109 of 4200 tokens. Descriptions are unchanged.

No Try it: it shows the next time a coordinator files tickets.

## Merge Danger

**Door:** two-way

**Blast Radius:** ticket filing

Docs only. Docket enforces nothing new.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
