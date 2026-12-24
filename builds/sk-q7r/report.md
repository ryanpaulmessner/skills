## Changed

- `skills/tickets/SKILL.md` → Docket approval parts: set `## Visual change`, attach defect captures with repeated `docket new --picture REF` in viewing order, or use `docket attach ID --picture REF` later. A path in prose is not an attachment. Keep local PNGs in the host checkout’s git-ignored evidence and never upload them; in pr-assets mode use a same-project PNG URL pinned to a full commit. Preserve `## Pictures` when replacing a body.
- `skills/to-tickets/SKILL.md` → Publish: one link to the rule for visual bug filing. No `description:` changes.

Commit: `1bae463b4570114a608fd9eead275cc9865143a7`, on `docs/sk-q7r-picture-rule`; worktree clean. No push or ticket status change.

## Review notes

- **Standards — Ready.** No findings. Diff against `a9b49541994a7e335aed367797a8d0818e29dcbd` is limited to the approved skill text, with one canonical rule, one pointer and unchanged frontmatter. `git diff --check` passed.
- **Spec — Ready.** No findings. Read both edited sections against sk-q7r and checked the flags, evidence modes and heading against Docket’s `catalog.rs`, `ticket_pictures.rs` and PR notes at `48cbad830237637749758d78aaf00fc12147d6c9`.
- **Risk — Not applicable.** No runtime code, persisted format, API, shared config or concurrency changed. Runtime filing, fresh agent sessions and browser checks were outside this docs-only brief.

## Evidence

Final gate ran at HEAD `1bae463b4570114a608fd9eead275cc9865143a7`. From `~/dev/utils/skills`, the launcher was `env TMPDIR=/var/tmp nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-q7r --gate 'python3 scripts/check.py' --gate 'python3 .claude/skills/verify-factory-stage-log/check.py'`. Recorded commands, in order (`builds/sk-q7r/gates.json`):

1. `python3 scripts/check.py` — exit 0.
2. `python3 .claude/skills/verify-factory-stage-log/check.py` — exit 0.

Final output (terminal `t7b4`, exit 0):

```text
check_gate sk-q7r: ok
gates docs/sk-q7r-picture-rule: ok
```

The first gate terminal (`t7b2`) failed because TLC hit the `/tmp` tmpfs per-user quota during `OneFault` (`java.io.IOException: Disk quota exceeded`); see `builds/sk-q7r/gate-fail-1.log`. The retry (`t7b4`) executed both commands with `TMPDIR=/var/tmp` and passed. A follow-up invocation (`t7b6`) with `TMPDIR=$HOME/.cache/gate-tmp` also exited 0 and printed the same output. The gate reused the passing receipt for the unchanged HEAD and command list; the command timestamps did not change, so `t7b6` did not rerun TLC. No worktree changes were made for either retry.

`docket check` in the main checkout returned valid with no errors and unrelated ticket warnings. No test sessions started.

## Remaining

No build work remains. Publication and ticket close-out are with the coordinator.
