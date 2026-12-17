---
id: sk-t9u.2
title: "dispatch: a launch command writes the brief skeleton, loop record and worktree, and starts the build"
type: task
status: closed
priority: 2
parent: sk-t9u
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull requests 42 and 43. First real build launched with it: sk-t9u.4, 'launch.py prepare' then 'start' (refused with blanks, exit 2; after filling, printed t15x, exit 0, loop record shows startup live/working, labels ticket and herdr.space set, cwd the worktree). 26 launch tests pass on main."
---

## Incident
Every launch on 2026-12-13 was a hand-typed script: worktree, base SHA, brief path, the standing rules pasted from memory, loop record, the hc run line, the startup check. Errors that came from typing it: a brief named test files that do not exist (sk-9ro.3); startup was confirmed inconsistently; standing rules drifted between briefs (the 'do not route around a guard' line appeared only after an incident).

## Build
skills/dispatch/scripts/launch.py <ticket> --name <build> [--also <ticket>...]: checks docket capacity; creates the worktree and branch with the ticket id in its name; resolves brief and report paths; writes the brief with the standing rules filled from one template file, and the task slots as named blanks (it refuses to start while one is blank); writes the loop record; runs hc run with labels and the owner variable; confirms native startup within 60 seconds; holds the second ticket of a two-ticket build.

## Acceptance
- [ ] Standing rules live in one file that the script and the skill both use
- [ ] Unit tests with fake hc and docket: refuses on no capacity, on an unfilled slot, on a default branch; records the address
- [ ] One real build launched with it

## Notes
- 2026-12-13 user: Found by the build: the dispatch skill's billing text names openai-codex/gpt-6-astra as the default, but every build on 2026-12-13 ran on openai-codex/gpt-6.3-astra (the owner's handoff). Told the build to keep the default in one place and set it to gpt-6.3-astra. All three names exist in pi.
- 2026-12-13 user: Merged in pull request 42. Open for its last line: one real build launched with launch.py. That will be sk-t9u.4, which also waits on sk-t9u.3; the coordinator removes sk-t9u.4's dependency on this ticket at that point, since the code it needed is merged.
- 2026-12-13 user: Rough edge seen on main: 'launch.py start <ticket>' with no prepared build prints a raw '[Errno 2] No such file or directory: .../loop.md' (exit 2 is right). It should say 'no build prepared for <ticket>: run launch.py prepare first'. Fix before closing.
- 2026-12-13 user: Message fix merged in pull request 43; on main the refusal now reads 'no build prepared for <ticket>: run launch.py prepare first'.
