---
id: sk-jdu
title: "Build completion read from pane text gave a false DONE in a narrow pane -> completion from a file or the board, not the screen"
type: chore
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-10
closed: null
close_reason: null
---

Incident 2026-12-10 (brand-cms coordinator, 10 panes in one window): panes shrank to 26 columns and 1 line. Pi wraps text itself, so the brief line "print DRAWERS-DESIGN DONE alone on the last line" produced a screen line that was exactly "DRAWERS-DESIGN DONE", and the coordinator's waiter (same rule as dispatch/scripts/pi-wait: a whole screen line equals the marker) reported DONE minutes after launch. Ryan: "that sounds like a design flaw if the size of a tmux pane can influence how the interactions work".

check: better API, in dispatch/scripts/pi-wait and the brief template of the dispatch skill
blocks: a pane 26 columns wide whose brief contains "print DRAWERS-DESIGN DONE alone on the last line": pi-wait must NOT report DONE
passes: the builder finishes and `foreman report <ticket> --path <report>` is recorded (or the report file named at launch exists and is stable): pi-wait reports DONE at any pane size

Proposal: completion = the board stage `reported` for the build session (pi-window already passes --report), with the report file as the offline fallback; the pane is read only for trust prompt, usage limit, exited. Also: pi-window --pane should refuse or open a new window when a split would make a pane smaller than a floor (for example 60x10).

State: filed. The coordinator's own waiter (scratchpad panewait.sh) now waits on report files.
