---
id: sk-52z.6
title: "Pi launches clean: no extension warnings after the harness cleanup"
type: task
status: closed
priority: 2
parent: null
blocked_by: ["dot-wzh"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Verified after dot-wzh (dotfiles PR 128) and the owner's 'task pi:settings': pi started interactively (default model) and as builds start it (env wrapper, --model anthropic/claude-haiku-5-5) in this repo. Both reached the prompt; a grep of 400 lines of scrollback for 'extension issues', 'warning', 'typebox', 'peerDependenc' and 'jev' found 0 in each. The seven old npm packages remain installed but unloaded; pruning is the owner's call."
---

## For you
When the Pi harness cleanup is done, starting `pi` shows no "Extension issues" block and no warnings. In particular, the pi-subagents typebox peerDependencies warning, which today appears twice on every start, is gone.

## Why now
Owner request. The warning appears on every interactive launch. Research sk-52z.2 (builds/sk-52z.2/report.md) found pi-subagents is never called in any build, adds about 40% of the fixed prompt, and causes this warning.

## Touches
Pi's packages and settings: `~/.pi/agent/settings.json` (not tracked in dotfiles) and `~/.pi/agent/npm/package.json`. This is the end-state check for the Pi cleanup that came out of map sk-52z: remove pi-subagents, pi-jev, pi-jev-eye, pi-jev-compaction and pi-jev-route, keep the Omarchy skills out of builds, and decide on pi-jev-lens.

## Leaves alone
Gate and wait speed work (sk-f6d, sk-myi). Which models builds use.

## How to check
Start `pi` interactively in a fresh terminal, and once as dispatch starts builds (`env … pi`). Neither start prints an "Extension issues" block or a "Warning:" line.

## Risk or cost
Removing pi-jev-lens also removes the `grep`, `find` and `ls` tools. If lens goes, the settings must add them back with `defaultTools`. An info line such as "pi-jev-compaction: ready" also disappears once that package is removed.

## Visual change
No

## Details
The owner pasted the current launch output on 2026-12-19: the pi-subagents peerDependencies warning, shown twice, plus "pi-jev-compaction: ready".

## Notes
- 2026-12-19 user: Coordinator: blocked by dotfiles dot-wzh (pinned Pi package list), where these removals land; sent the removal list to the dotfiles coordinator (t2j8). Parent map sk-52z closed before this was filed, so docket won't take a hold on it; the blocker records the wait.
- 2026-12-19 user: dot-wzh merged (dotfiles PR 128, 971765f). Pi's settings fragment now keeps packages to house-guard only, sets defaultTools (read, bash, edit, write, grep, find, ls) and excludes skills/omarchy* and skills/superwhisper. It takes effect after the owner runs 'task pi:settings' (dotfiles owner step dot-s-abd0d4d507b70952). Then the coordinator runs the clean-launch check.
