## Summary

One command starts or finds both sessions for a repo: the coordinator loop and the chat session you talk to.

```text
coordinator-start --pair <repo>
  find live sessions for this main checkout by Herdr label, never by name
    role=coordinator   named <repo>         (unchanged)
    role=owner-chat    named <repo>-chat    (new)
  neither live  → start the coordinator, then chat, in one Herdr space
  one live      → start the other in the same space
  both live     → start nothing
  focus the chat session
```

- A second live session with the same role for the same checkout is refused, not guessed at. So is a pair whose two sessions carry different space labels.
- A finished session is resumed as before; its role and folder are now verified with `hc get` before it is trusted.
- Either role can run on pi: `--agent pi --model <provider/model>` for the coordinator, `--chat-agent pi --chat-model <provider/model>` for chat. Claude Code stays the default.
- `skills/dispatch/chat.md` (new) is the chat session's role: answer from the records, record what you say as tickets and notes, file questions that come from the conversation, and leave launching, holding, publishing, merging and closing to the coordinator.
- `orient` gains a short block saying what each role leads with. Only the chat session skips orient's capture-only ticket filing; coordinators keep it.
- Without `--pair`, `coordinator-start` behaves as before, except that two live coordinators for one checkout are now refused.

## Try it

After merge, in a terminal on this machine:

```text
~/dev/utils/skills/skills/dispatch/scripts/coordinator-start --pair ~/dev/utils/skills
```

You should see `skills: already running at t75` and `skills-chat: started at <address>`, with the new chat session focused in the skills space. Run it again: both lines say `already running` and nothing new starts. Ask the chat session what is waiting on you; it should answer from docket without launching or merging anything.

The guards that stop a chat session from running coordinator commands are not in this change (dotfiles ticket dot-wpb), so for now the chat session follows its role by instruction only.

## Evidence

- **Before:** `coordinator-start` knew one role per repo and always launched Claude Code.
  **After:** command-line tests with a fake `hc` cover all four live-pair combinations, the duplicate and wrong-space refusals, a changed role on a finished session, chat-only recovery, pi argument order and session reuse, and the unchanged global, headless and focus paths: 44 focused tests.
- `python3 scripts/check.py`: 68 skills, 0 errors. `skills/dispatch/SKILL.md` is 7,732 of 9,000 bytes.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 318 tests pass, also under Python 3.9.

**Not verified:** no real sessions were started and no fresh chat session was tried against its prompt. The Try it above is the first live run.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

`coordinator-start` is what docket runs to start coordinators. The single-role paths are covered by the existing tests; the one behaviour change there is the duplicate refusal.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
