---
id: sk-nda.11
title: "coordinator-start: run from inside a same-named Herdr space, it joins that space instead of making a second one with the same title"
type: bug
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 49. Owner's repeat (step sk-s-ee7eec9cc0cd1428, done 2026-12-14): in a hand-made space titled we_go_next_dev he ran coordinator-start; herdr-app ls shows that one space (id sp23093c…) with tab 1 holding his shell t17p and tab 2 holding the coordinator t17q (role=coordinator, cwd the repo's main checkout); no two spaces share a title."
---

## Incident
2026-12-14, owner: made a Herdr space named dotfiles by hand, ran 'coordinator-start --focus .' from a shell in it (t16r, herdr.space=spc2046eee7c671df4d3bbcfe725e65296, where 'dotfiles / 1'). The coordinator t16s started and works, but 'herdr-app ls' shows two spaces titled dotfiles: the hand-made one (folder ~/dev, holding only t16r) and a label space 'dotfiles' (folder ~/dev/dotfiles, holding t16s). After he switched away it was 'gone from my tab'. Cause, verified in the script: start() always passes --label herdr.space=<repo name>, which makes its own space regardless of where it was called from.

## Build
- Probe first (unknown API): does 'hc run --label herdr.space=<existing space id>' place the terminal in that hand-made space, and in which tab? Read 'hc --skill' and 'herdr-app --skill'; test in a scratch space the build makes, never the owner's.
- If the caller (HC_TERMINAL_ID) is in a space whose title equals the repo name, start the coordinator in the caller's space. Otherwise keep today's label space. Reuse and --focus unchanged.
- If the probe shows it cannot join, report options instead (for example: refuse with a line naming the existing label space, or focus the new space and print its name).

## Acceptance
- [ ] Test with fake hc/herdr-app for both branches, failing first
- [ ] Real check in a scratch space: one space with that title afterwards, holding both the shell and the coordinator
- [ ] Owner repeats his steps in a repo with no coordinator and sees the coordinator in the space he is in
