## Summary

Builders are told to create and change files with the edit or write tool, so the guard stops refusing writes it can't place, such as heredocs, `cat >>`, `tee` or `sed -i` in compound commands.

```diff
 factory/workers/builder/worker.md   (standing rules)
+- Create and change files with the edit or write tool, not heredocs, `cat >>`, `tee` or `sed -i` in a compound command: the guard refuses writes it can't place.
```

Tickets: sk-uxi

## Evidence

- `test_edit_tool_rule_is_in_worker_body_once`: fails before the line was added and passes after. It checks the line appears once in the worker body and isn't in the rendered brief.
- `test_first_prompt_starts_with_worker_body_then_brief_without_repeating_rules`: the line appears once in the prompt.
- Gates: `scripts/check.py` and the dispatch suites on the current Python and on 3.9, all OK.

No Try it: the next build's prompt carries the line.

## Merge Danger

**Door:** two-way

**Blast Radius:** build prompts

One line of prompt text.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
