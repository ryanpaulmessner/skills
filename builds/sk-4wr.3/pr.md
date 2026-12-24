## Summary

A pi session now gets the same turn-end checks a Claude Code session gets. Before, pi had none: a pi coordinator could stop with a Go ticket stalled, and a pi chat session could end a turn on an unrecorded ask.

```text
pi agent turn ends  (agent_before_settle, outcome completed)
  house-guard runs, from the shared hooks folder, through hook-python.sh --stop:
    recorded-asks.py   (5 s)      stalled-go.py   (15 s)
  either blocks      → its message is added to the conversation and pi continues once
  both pass          → the turn ends, nothing added
  a hook cannot run  → one notice in the conversation, the turn still ends
  agent_settled      → the one-continuation guard resets
```

- Which check applies to which role is decided by the hooks themselves (they read the live Herdr role label, dotfiles pull request 93). house-guard adds no role logic of its own.
- `recorded-asks.py` reads a Claude Code transcript. For a turn that ends with a question, house-guard writes the successful bash commands since the last prompt to a private temporary file in that format, then deletes it.
- Pre-command checks are unchanged and still fail closed. A test confirms that a role refusal from the shared shell guard reaches pi's bash tool word for word.

## Evidence

- **Before:** pi has no Stop hooks, so neither turn-end check ran in any pi session.
  **After:** `node pi/house-guard/test.ts` prints `all ok`, with new cases for a block that continues, a pass that ends, one continuation at most, a hook that fails, exits 2, prints malformed output or is missing, the transcript projection, and the role refusal.
- A real pi 1.8.0 session in a scratch repository with fake hooks: each hook was called exactly once with `{"hook_event_name":"Stop","stop_hook_active":false,"cwd":"…","last_assistant_message":"Question?"}`; the blocking one's text arrived as the next user message and the screen showed `Question?` then `continued`.
- The pi API was read from the installed documentation before use: "`agent_before_settle` is the final actionable boundary: it can append session entries and request one continuation."
- `python3 scripts/check.py`: 68 skills, 0 errors. `python3 -m unittest discover -s skills/dispatch/scripts`: 353 tests pass, and `-s scripts`: 7 pass, both also under Python 3.9.

**Not verified:** a pi session that actually carries a role label; that is the trial (sk-4wr.8). Known limits: pi continues once per turn end, where Claude Code can be blocked repeatedly; and after pi compacts its context an earlier recorded ask may not be in the projected transcript, which can cause one extra reminder.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

house-guard is loaded by every pi session on this machine, builds included. Every pi turn end now starts two short hook processes. For a session with no role label the hooks exit without output, so builds should see no change; if a hook misbehaves, the session gets one notice and still ends its turn.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
