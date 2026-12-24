## Summary

Dispatch pins the Herdr (`hc`) version it was tested with, and a short live check proves the `hc` calls dispatch relies on still work. A Herdr upgrade that breaks how builds launch or are found is caught at upgrade, not in the middle of a build. `coordinator-start` warns, without refusing, when the installed `hc` isn't the pinned one.

```diff
 skills/dispatch/scripts/
+  hc_version.py      HC_PIN = "0.1.23"
+  hc-contract.py     run a labelled scratch shell → ls --label → get → send → wait → read → kill → rm
 coordinator-start
+  hc --version != pin → one stderr line naming the untested version and the check command (stdout unchanged)
 recovery.md
+  after a Herdr upgrade: run hc-contract.py; bump the pin only after it passes
```

Tickets: sk-d0k

## Evidence

- **Before:** on `hc 0.1.24`, coordinator start printed no warning, and the contract check didn't exist.
- **After:** tests cover:
  - a silent start on the pin
  - a one-line warning with valid headless JSON on another version
  - a wrong `hc ls --label` shape
  - a malformed launch reply
  - a tty echo with no shell reply

  Each failure case leaves no terminal record.
- Live on this machine: `hc 0.1.23 contract passed: run, ls --label, get, send, wait, read, kill, rm` in 4.3 seconds, and the listing afterwards was empty. Two overlapping runs each removed only their own terminal.
- Gates at a6555f7: `scripts/check.py` and the dispatch suite on both Pythons all pass.

## Try it

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/hc-contract.py
```

You should see `hc 0.1.23 contract passed: …` in a few seconds, and no new terminal left in Herdr.

Running the check automatically after a Herdr upgrade is dotfiles' part, routed to its coordinator.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinator start

Adds at most one warning line. The contract check runs only when someone runs it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
