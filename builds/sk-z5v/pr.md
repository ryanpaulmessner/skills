## Summary

When something a repo's approved work waits on clears, its coordinator now gets one wake line instead of sitting idle until some other notice arrives. Triggers:
- a limit hold's model mark expires;
- a hold goes stale;
- an approved ticket becomes unclaimed (for example, after its hold is released or its question is answered).

```text
recheck.py [--repo PATH | --all] [--watch --interval 900]
  for each live, non-parked repo (docket coordinator --json)
    go-state.py → ready_to_resume, stale_holds; docket ready --go → unclaimed
    new items since last announcement?
      hc send <coordinator> "[dispatch] recheck: ready_to_resume sk-x; unclaimed sk-y"
      record them (per-repo state file, flock + atomic write)
    go-state exit 1 or hc send failure → send nothing, keep state
  --watch: sleep until the earliest limit reset + 1s (from hold-limit holds or limited.json),
           at most --interval; wake early when limited.json changes or on SIGHUP
```

It never launches, claims or releases anything. `SKILL.md` gets a wake-ups row for `[dispatch] recheck: …`, and `go-queue.md` notes the line is only a prompt to reread.

Running it as a service is dotfiles' part, dot-n2g: a systemd user unit here and a launchd agent on work_mac.

Tickets: sk-z5v

## Try it

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/recheck.py --repo ~/dev/utils/skills
```

It prints a JSON summary with `next_wake`, and sends a line only if something new is ready. To watch in the foreground: `python3 -I …/recheck.py --all --watch --interval 900`.

## Evidence

- **Before:** on 2026-12-18 brand-cms's approved tickets sat idle for about 1.5 hours after a sign-in was restored, because nothing woke its coordinator.
  **After:** `test_recheck.py` (15 tests, Python 3 and 3.9):
  - An expired limit hold wakes once, and an active one doesn't.
  - Items are not re-announced.
  - `stale_holds` and `unclaimed` combine into one line.
  - go-state exit 1 and `hc send` failures send nothing and keep state.
  - Parked repos are skipped, and covered repos wake the global coordinator.
  - `next_wake` prefers the earliest reset.
  - `--watch` wakes on a `limited.json` change and exits on SIGTERM.
- Live: a scratch terminal (t2sd, stopped) received exactly one `[dispatch] recheck: ready_to_resume …` line on the first run and none on the second.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

A new script and two doc rows. Nothing runs it until dot-n2g installs the service.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
