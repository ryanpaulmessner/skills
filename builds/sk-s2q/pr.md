## Summary

When a repo's coordinator was ended by a hang-up, starting one again resumes its session instead of beginning fresh, and says what happened.

```text
coordinator-start [--focus] [--fresh] [repo]
  a live coordinator exists                         -> reuse, as before
  else look at the repo's most recent finished coordinator (by finished time)
    ended by hang-up or termination (exit 129/143, or signal 1/15)
      prints "<repo>: last coordinator <addr> ended by hang-up at <time>"
      session id known -> claude --resume <uuid> "<reconnect prompt>", same name, labels and space
                          prints "<repo>: resumed <addr> at <new addr>"
      not known        -> fresh start, with the reason
    exited normally, or none, or --fresh             -> fresh start
  new coordinators start with --session-id <uuid>, recorded as a `session` label on the terminal
  unlabelled (older) coordinators: the final "claude --resume <uuid>" footer line, strict UUID,
    and only if that session's file exists for this checkout
  --focus --expect is unchanged: it never starts or resumes anything
```

The reconnect prompt tells the resumed coordinator its terminal was closed and its address changed, and to re-read its queue and send each live build the new address before continuing. `orient` reports an unexpected end for the repos it reads; `recovery.md` describes the rule.

**Cause found by the probe:** closing a coordinator's pane, or closing the space it is in, ends it with exit 129, reason "killed", even though it outlives its parent. Closing the launching shell's space does not end a coordinator that sits in another space.

## Try it

After merge, for We Go Next or GW2 (both coordinators ended by hang-up on 2026-12-14 and both have a resumable session): start the coordinator as before, from the docket window or with

```sh
coordinator-start --focus ~/dev/games/gw2
```

You should see `gw2: last coordinator t1bh ended by hang-up at …` and `gw2: resumed t1bh at <new address>`, and the session should pick up its earlier conversation and begin by re-reading its queue. `--fresh` starts a new one instead.

## Evidence

- **Before:** two coordinators (we_go_next_dev t17q, gw2 t1bh) ended with exit 129 fourteen seconds apart; nothing reported it and the only way back was a fresh session. Reproduced in scratch spaces: pane close and space close each give finished / 129 / killed.
  **After:** in a scratch space with a harmless program in place of Claude, after closing the pane the launcher printed `sk-s2q-check: last coordinator t1c3 ended by hang-up at 2026-12-13T23:17:29-05:00` and `sk-s2q-check: resumed t1c3 at t1c4`; the new terminal had the same name, role, space and session label, and `--resume <that uuid>` in its command.
- Tests failed first (9 failures before the change; 5 more for the reconnect prompt): notice line; newest normal exit beats an older hang-up; labels and placement; the footer fallback rejects anything but a lone strict UUID; `--fresh`; a live coordinator always wins; a `claude` that rejects `--session-id` falls back to today's launch.
- Review fixed two Important findings: a finished terminal with no recorded folder matched the caller's repo; a resumed coordinator got no prompt and would have sat idle at a new address.
- 145 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** no real Claude session was resumed; the check proves the launcher's side, not that the conversation restores or that the resumed coordinator re-announces itself. Who or what closed the two panes or spaces is not known. Two starts at the same moment can still race, as before.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Starting a coordinator for a repo whose last one was hung up now resumes it, including from the docket window's Start, which has no "fresh" choice; a session you closed on purpose comes back unless you pass `--fresh`.

**Ordering with docket (from its coordinator):** the installed docket window accepts exactly one stdout line from the launcher. Until docket-dnc.37.22 is installed, a resume started from the window's Start (two lines) is shown there as a launcher failure even though the coordinator came back. From a shell nothing is affected. Merging this before that docket change is safe but will look wrong in the window.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
