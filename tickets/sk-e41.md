---
id: sk-e41
title: "pi/house-guard/live.py: 35 second pi timeout fails the probe when the machine is busy"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 82 at head 6f663a6: the probe closes pi's standard input (cause of the hang: pi -p reads piped stdin to the end), timeout configurable, exit 3 with one line. Open-pipe run hung before and passes after."
---

2026-12-14, after merging sk-gu6: the first run of python3 pi/house-guard/live.py from main ended in subprocess.TimeoutExpired (pi ... timed out after 35 seconds) while another build was running its test suite; the rerun a minute later passed with all three expected lines. The probe is the close-out evidence for guard changes, so a load-dependent failure reads as a broken guard. Fix: a longer or configurable timeout, and on timeout print one line saying the probe did not finish (not a traceback) with a distinct exit code so it is not mistaken for a guard failure.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: Cause found 2026-12-14: not load. pi -p reads piped stdin to the end; the probe inherited an open pipe and pi never sent a request. Fixed with stdin=DEVNULL plus a one-line exit 3 on timeout.
