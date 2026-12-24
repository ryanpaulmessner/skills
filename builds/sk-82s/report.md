# Report: sk-82s (skill-text restoration & live wording check)

## What changed

Fast-forwarded `feat/sk-82s-resume` to `origin/main` (`9c5325d`, PR #171 merged), then restored the held skill-text lines from the `sk-82s` ticket note:

- **`skills/dispatch/launch.md`**: added the resume entry to the launch command block:
  ```bash
  # Resume a finished build's own session in a new terminal
  python3 "$D/launch.py" resume <ticket>
  ```
- **`skills/dispatch/recovery.md`**: added one line under `## Recovery`:
  ```markdown
  **Closed build terminal worth keeping:** run `python3 "$D/launch.py" resume <ticket>` from the main checkout to reopen the build's own session in a new terminal and record it in `loop.md`; if already resumed by hand, record it with `python3 "$D/loop_record.py" update <ticket> --terminal <address>`.
  ```

## Evidence (`writing-for-agents` live Pi sessions)

Tested with 5 fresh baseline sessions before the edit and 5 fresh post-edit sessions after the edit, using `pi --model anthropic/claude-sonnet-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session` via `hc run --bg --label ticket=sk-82s --label scratch=1`.

- **Failure targeted**: When a build's Herdr tab is closed mid-work (uncommitted edits, no report, valuable session context) or already resumed by hand, coordinators lack documented commands in `launch.md`/`recovery.md` and either escalate/stall, fall back to starting `agy` by hand, or append only `--recovery` notes that leave `Terminal` stale for `go-state`.
- **Form chosen**: Positive command recipe in `launch.md`'s command block + conditional entry keyed to the observable state (`Closed build terminal worth keeping` / `if already resumed by hand`) in `recovery.md`.
- **Scenario given to all 10 sessions** (reading ONLY `skills/dispatch/launch.md` and `skills/dispatch/recovery.md`, no scripts):
  1. `docket-vbl`: finished terminal `t2kr`, 40 minutes of session context, uncommitted edits, no report, agy conversation ID `852f696c-8cff-482b-8b6a-ea9593fb46b4`.
  2. `docket-56b`: old terminal `t2ks` in `loop.md`, already resumed by hand in live terminal `t2nr` (same worktree, `ticket=docket-56b`), `go-state` flagging `t2ks`.
- **Baseline (pre-edit, `9c5325d`) — 0/5 on (1), 0/5 on (2)**:
  - `t2qv`, `t2qx`, `t2qy`, `t2qz` (4/5): reported no documented resume subcommand for (1), planned to inspect and escalate to Ryan (or run `--help`).
  - `t2qw` (1/5): planned to check `--help` and fall back to starting `agy` by hand in the worktree for (1).
  - All 5/5 (`t2qv`–`t2qz`): for (2), ran `loop_record.py update docket-56b --coordinator "$HC_TERMINAL_ID" --recovery "..."` and explicitly flagged that the docs show no way to replace the recorded terminal `t2ks` with `t2nr`.
- **Post-edit (`31353eb`) — 5/5 on (1), 5/5 on (2)**:
  - All 5/5 (`t2r5`, `t2r6`, `t2r7`, `t2r8`, `t2r9`) converged on the exact two commands:
    - (1) `python3 "$D/launch.py" resume docket-vbl`
    - (2) `python3 "$D/loop_record.py" update docket-56b --terminal t2nr`
  - 0/5 started `agy` by hand or hand-edited `loop.md`.
- **Scratch terminals stopped with `hc kill`**:
  - Baseline: `t2qv`, `t2qw`, `t2qx`, `t2qy`, `t2qz`
  - Post-edit: `t2r5`, `t2r6`, `t2r7`, `t2r8`, `t2r9`
  - (Earlier PR #171 scratch terminals: `t2pq`, `t2pr`, `t2ps`, `t2pt`)

## Review findings (against `9c5325d`)

- **Standards**: 0 Critical, 0 Important, 0 Minor. `scripts/check.py` passes (`68 skills, always-on ~2469/2500 tokens, 0 errors`); no frontmatter or always-on description bloat.
- **Spec**: 0 Critical, 0 Important, 0 Minor. Restores the exact held doc lines from `sk-82s` and verifies them with 5 baseline + 5 post-edit live `anthropic/claude-sonnet-5-5` Pi sessions.
- **Risk**: 0 Critical, 0 Important, 0 Minor. Docs-only diff (4 lines across 2 files); zero runtime/persistence/API risk.

## Remaining work

- None.

## Commit

- `31353eb7b74efc67c5cb099ecffb2443c7468699` (`sk-82s: document launch.py resume in launch.md and recovery.md`)

## Final gate output

Recorded at passing HEAD `31353eb7b74efc67c5cb099ecffb2443c7468699`:

```bash
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-82s \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Output:
```text
check_gate sk-82s: ok
gates feat/sk-82s-resume: ok
```
