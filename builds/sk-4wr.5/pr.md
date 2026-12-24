## Summary

What you tell the chat session reaches the coordinator as a recorded instruction with an id, and "stop that build" blocks the next launch, send, push or install for that ticket even while a gate is running.

```text
chat:         instruct.py new <ticket> --text '…' [--stop]
                ticket note  [instruction <id>] …        (a stop also names the round and terminal)
                read the note back → "recorded <id>" → one hc send to wake the coordinator
coordinator:  go-state.py → "pending_instructions": [{id, ticket, kind}]     read first on every wake
                instruct.py outcome <ticket> <id> seen|acting|paused|done --evidence '…'
                instruct.py stop <ticket> <id>
                  recheck loop, live address, ticket label, worktree
                  note "acting" and read it back → hc interrupt <address> → hold the ticket → note "done"
chat:         instruct.py status <id>   → recorded, seen, acting, paused or done, from the notes
```

- **Outcomes are ticket notes** (`[instruction <id> done] <evidence>`), so the ticket alone shows what was asked and what became of it. Nothing here writes a build's loop record.
- **Transitions come from the merged handoff model** (`handoff_model.step`); an illegal one is refused. A crash or an uncertain result goes to paused, and only a lookup recorded as evidence can requeue or finish it.
- **Stop guard.** `launch.py start` (first launch and fix round), and `closeout.py` push, pull request create or edit, and install, re-read the ticket's notes under the same lock the stop takes, at the last step before the effect. Gates do not hold that lock, so a stop saved during a gate blocks the push that follows.
- **Resume** is a later ordinary instruction recorded done after the stop is done. It does not release a hold or waive Go, design, capacity or approval.
- **Chat never interrupts or holds.** With two possible targets it refuses and tells chat to file one clarifying question.
- A failed wake still prints `recorded`; the instruction is found by the next `go-state.py` read.

## Evidence

- Command-line tests with fake `hc` and `docket`: recorded and exactly one wake; failed wake still recorded and listed as pending; illegal transition refused; a stop interrupts only the verified terminal, holds the ticket and records the result; two matching builds refuse with nothing written or interrupted; no interrupt when the "acting" note cannot be read back; a stop written during a gate makes the following push refuse and the remote has no branch; publish, install, launch and round send proceed after a recorded resume; an instruction for a ticket with no build creates nothing under `builds/`.
- Real docket in a scratch repository with temporary home and config folders: new → missed wake → pending → acting → status → done → status → empty pending. `docket check` valid; an existing loop record was byte-identical before and after.
- `go-state.py` from this branch against this repo's real records: 0.4 seconds, existing keys and exit codes unchanged.
- `python3 scripts/check.py`: 68 skills, 0 errors. `skills/dispatch/SKILL.md` is 8,282 of 9,000 bytes.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 353 tests pass, also under Python 3.9.

**Not verified:** a real interrupt, and a real chat session using the command; both belong to the trial (sk-4wr.8). There is no timer: a coordinator that gets no wake-up at all sees an instruction at its next wake or turn end. Commands run outside these entry points (a raw `git push`) are not guarded.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

`go-state.py`, `launch.py start` and `closeout.py publish` are on every coordinator's path in every repo. Each now reads the ticket's notes before acting; with no instruction notes on a ticket the behaviour is as before. If the note read fails, the launch or push is refused, not allowed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
