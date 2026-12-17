## Summary

The skills now route each kind of ask to the owner to its own place, and step records are published and reconciled like other records.

```text
Owner asks (dispatch SKILL.md, tickets SKILL.md)
  a decision               -> docket question new --ticket <id> --kind choice|confirm
  only Ryan can act        -> docket step create '<instruction>' --ticket <id> [--copy '<command>'] --then 'Resume <id>: <next>'
  a pull request           -> neither: the Pull requests screen
  waiting on a ticket/fact -> docket hold (no longer used for owner actions)

Wake-ups
  [docket step <id>] done | cannot do
    -> docket step show <id> --json
    -> done: verify the result yourself where possible, then resume the ticket in `then`; failed check: pause
    -> cannot_do: read reason, replan

sync-main.py, closeout.py records
  managed folders: tickets/, questions/, builds/  + steps/
```

The old sentence telling a coordinator to hold a ticket "waits on owner" is replaced, not kept beside the new one. `dispatch/SKILL.md` is 9,568 bytes (cap 9,800).

## Try it

Nothing to run by hand. You have already used both ends: the step for sk-nda.11 was created with `docket step create`, and your "done" came back as the wake-up line this adds to the table.

## Evidence

- **Before:** five fresh sessions told "the next move is the owner running a command on his machine" all chose an owner hold, 0 of 5 a step; given `[docket step x] done`, 0 of 5 read the step and verified before resuming.
  **After**, same prompt on the real branch files: 5 of 5 wrote `docket step create` with the ticket and a `--then`; 5 of 5 read `docket step show x --json`, verified independently before resuming, and paused on a failed check.
- Script tests failed first (`local change blocks update: steps/a.json`; `steps/s.json` missing from the records diff) and pass. 121 dispatch script tests and `python3 scripts/check.py` (always-on budget one token lower) were rerun by `closeout.py publish` on the merged branch.
- The edit to `skills/tickets/SKILL.md` that the guard had refused was made by the build with a normal pi edit after skills pull request 50, which is that fix's live check.

**Not verified:** the sessions are dry runs on one scenario. The text describes only flags in the installed `docket step` help; `--evidence` and a result field are not installed and are not mentioned.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Coordinators that reload the skill stop using owner holds for owner actions. Existing holds keep working.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
