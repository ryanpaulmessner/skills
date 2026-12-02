---
id: sk-tw7
title: "foreman and dispatch skills use the new CLI results; check skill examples with foreman help --check"
type: task
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-02
closed: null
close_reason: null
---

Part of the foreman epic "A CLI that tells the truth". Spec: `~/dev/foreman/docs/specs/cli-truth.md` (decision 9). Blocked by the foreman tickets for exit codes and `foreman help` (ids in the note below); do not start before the new CLI is installed.

## What to build

- The `foreman` skill's outcome tables list the result kinds and exit codes of the new CLI, and the rule "after `unknown` or `queued`, wait on the id; never ask again" replaces today's text about warnings. The `dispatch` skill's brief template and close-out steps use the same words.
- The skills repo's own check runs `foreman help --check` on the skill files, so a skill example with an unknown command or flag fails the check.

## Acceptance

- [ ] No skill text tells an agent to read `warning` to learn if an ask was saved; it names `kind` and the exit code.
- [ ] `foreman help --check` passes on every skill file that has a `foreman` example, and the repo check runs it.
- [ ] A skill example with a wrong flag fails the check (shown one time, then reverted).

## Notes
- 2026-12-02 claude: Blocked by foreman tickets fm-y8g.4 (exit codes for ask and wait) and fm-y8g.5 (foreman help). Epic: fm-y8g.
