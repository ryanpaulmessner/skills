---
id: sk-9mt
title: "Restart refuses after a second failed attempt; retire leaves earlier attempts"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 185: restart skips finished earlier attempts of the same build (name, worktree, ticket label); retire removes them."
kind: break_fix
---

## For you
Restarting a build twice works, and retiring a build removes every terminal it left behind. Today a second restart refuses with "name in use", and retire leaves earlier failed attempts lying around.

## Why now
2026-12-18, from the dotfiles coordinator (t2j8) recovering dot-vu4:
- t2rk failed.
- `launch.py restart` created t2rp, which also failed.
- The next restart refused with `name in use: <build>` because finished t2rk still held the name. It worked only after `hc rm t2rk` by hand.
- Retire later removed the recorded terminal but left finished t2rp behind.

In `launch.py` `available()` (~line 204), a finished terminal is skipped only when it is `previous` (the terminal `loop.md` recorded last). Any other row with the same name raises `name in use`. Retire removes the recorded build terminal and `scratch=1` sessions only.

## Touches
- `skills/dispatch/scripts/launch.py` `available()`: when a finished terminal carries this build's name, its own worktree as cwd and this ticket's `ticket=` label, count it as an earlier attempt. Remove it with `hc rm`, or ignore it, rather than refusing. A finished or live terminal with the name but a different cwd or ticket still refuses.
- `skills/dispatch/scripts/closeout.py` retire (`remove_terminals`): also remove finished terminals with the build's `ticket=` label and the build's name or worktree, not only the recorded one.
- Tests in `test_launch.py` / `test_closeout.py`: two failed attempts, then restart succeeds and retire leaves no terminal behind.

## Leaves alone
Live terminals, and other builds' or repos' terminals.

## How to check
With fakes: finished t1 and finished t2 (recorded) for the same build. `restart` starts t3 with no refusal, and `retire` removes t1, t2 and t3.

## Risk or cost
Low. The ownership match (name, worktree and ticket label) keeps it from touching unrelated terminals.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
