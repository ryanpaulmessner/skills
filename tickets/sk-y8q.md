---
id: sk-y8q
title: "recheck.py --watch exits non-zero after repeated failed reads"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-z5v"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 190: recheck --watch exits 1 after 3 consecutive all-failed passes and stops at once on SIGTERM via a self-pipe; a running pass finishes first."
kind: break_fix
---

## For you
A broken recheck watcher shows up as failed instead of looking healthy. Today it can fail every read for hours while systemd reports it active, so nobody is woken and nobody notices.

## Why now
2026-12-18, the dotfiles coordinator (t2j8) during dot-n2g's live check: under systemd, every docket call from `recheck.py --watch` failed, because a stale mise shim for `docket` shadowed `~/.cargo/bin/docket`. The process stayed up and `systemctl --user` showed it active, so `Restart=on-failure` and the doctor check saw nothing wrong. The PATH fix is dotfiles PR 108.

## Touches
- `skills/dispatch/scripts/recheck.py` `--watch`: count consecutive passes where every repo read failed (go-state exit 1, a docket or `hc` error, or the coordinator listing unreadable). After N in a row (for example 3), exit non-zero with the last error on stderr, so the service manager restarts it and marks it failed. A pass with at least one good read resets the count. A one-shot run already returns its result.
- Optional: print a one-line health summary per pass to stderr (repos read OK or failed), so the journal shows it.
- Tests in `test_recheck.py`: three failing passes exit non-zero, and a success in between resets the count.

## Leaves alone
Wake behaviour and dedup state. The unit files are dotfiles' (dot-n2g).

## How to check
With fakes: `--watch` with a docket that always fails exits non-zero after the third pass. With one passing read in between, it keeps running.

## Risk or cost
Low. A flapping dependency could restart the watcher, which is the point.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: Added scope (2026-12-18, dotfiles t2j8 live check): on SIGTERM, handle_stop only sets a flag and time.sleep(poll_step=5) resumes after the handler (PEP 475), so a stop takes up to 5s. Omarchy's user manager has DefaultTimeoutStopUSec=2s, so systemd SIGKILLs the watcher (journal: stop-sigterm timed out, status=9/KILL), which could cut a state write or hc send mid-pass. Fix: wait on a threading.Event set by the handler instead of time.sleep, so --watch exits at once between passes; a pass in progress finishes first.
