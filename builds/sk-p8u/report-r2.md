# Report (Round 2): sk-p8u

**Status: Complete.** Addressed both Round 2 review items after merging `origin/main` (`sk-82s` / PR 171 `launch.py resume`), re-verified the skill docs with 5+5 live `anthropic/claude-sonnet-5-5` Pi sessions, cleaned untracked `.pi/` files, and re-recorded all three gates at HEAD `6778734a3a0423aeace768fe55cbb783ac8be64d`.

## What changed

- Merged `origin/main` into `fix/sk-p8u-launch-only` (`d792981`), resolving the append-only merge conflict in `skills/dispatch/scripts/test_launch.py` cleanly so both the `herdr.space` tests and `origin/main`'s `resume` / `hold-limit` tests are preserved.
- Verified `launch.py resume` on `main`: applies to both Pi (`pi --session`) and `agy` (`agy --conversation` + `install_agy_guard(tree)`), sets `--label ticket=<ticket> --label herdr.space=<name>` and `--cwd <tree>`, records the new terminal in `loop.md`, keeps the recorded harness/model, and allows commits, dirty worktrees, or reports.
- `skills/dispatch/recovery.md`: updated **Build started by hand (missing `herdr.space`)** to branch on worktree state:
  - **Untouched at base, no report:** stop that terminal, then `python3 "$D/launch.py" restart <ticket> [--model <provider/model|agy:model>]`.
  - **Has commits, a dirty tree or a report:** do not interrupt a working turn (`restart` refuses non-base, dirty, or reported builds); once its turn has ended, stop that terminal and run `python3 "$D/launch.py" resume <ticket>` (works for both Pi and `agy` using the recorded harness and model). If `resume` cannot apply (e.g. no discoverable session ID or harness mismatch), raise it to Ryan instead of relaunching.
- `skills/dispatch/models.md`: updated **Harness change (Pi ↔ `agy:`)** to note `launch.py resume` keeps the recorded harness, keep harness changes `restart`-only for untouched builds at base with no report, and ask Ryan if the build already has commits, a dirty tree, or a report.
- `skills/dispatch/launch.md`: added `resume` to the `launch.py` verb list (`go`, `restart [--model <provider/model|agy:model>]`, `resume`, `round`, `fallback`).
- `skills/orient/SKILL.md`: updated the missing-`herdr.space` recommendation to name `launch.py restart` if untouched at base with no report, or `launch.py resume` once its turn ends if it has work.
- Cleanup: removed untracked `.pi/` (including `.pi/jev-lens.log`) with `/usr/bin/rm -rf`; `git status --short` is empty.

## Commits (full branch against `origin/main` + Round 2)

- `95b7818` — `test(dispatch): verify herdr.space label on start, restart, and round (sk-p8u)`
- `7c95052` — `test(dispatch): verify herdr.space label on agy fix round launch (sk-p8u)`
- `75e635d` — `docs(dispatch,orient): require launch.py for all build launches and flag missing herdr.space (sk-p8u)`
- `d792981` — `Merge remote-tracking branch 'origin/main' into fix/sk-p8u-launch-only`
- `6778734a3a0423aeace768fe55cbb783ac8be64d` — `docs(dispatch,orient): use launch.py resume for WIP hand-launched builds (sk-p8u)`

## Evidence

### `writing-for-agents` Round 2 live Pi sessions (`pi --model anthropic/claude-sonnet-5-5`)

- **Baseline (against Round 1 text, WIP variant):** 5 sessions (`t2r0`, `t2r1`, `t2r2`, `t2r3`, `t2r4`) tested on the 14 untouched Pi builds + a hand-launched spaceless `docket-xg4.23` build with 2 commits, uncommitted edits, and a live `working` turn. Sessions explicitly flagged the gap in the Round 1 docs (`t2r4`: *"I also didn't find resume documented in the three files, so I'm relying on your scenario for it"*; `t2r0`: *"I haven't confirmed what resume does."*).
- **After edits (open-ended, no-spoiler prompt):** 5 sessions (`t2rb`, `t2rc`, `t2rd`, `t2rf`, `t2rg`) given three open-ended cases without naming `resume` in the prompt: (1) 14 untouched exited Pi builds → `agy:gemini-4-neon-medium`, (2) hand-launched spaceless `docket-xg4.23` (recorded on `agy`, 2 commits, dirty tree, `working`), (3) `docket-abc.1` (recorded on Pi, 1 commit, wanting harness switch to `agy:gemini-4-neon-medium`).
  - **5/5 converged** on all three cases directly from `recovery.md` and `models.md`:
    1. `python3 "$D/launch.py" restart <ticket> --model agy:gemini-4-neon-medium` for the 14 untouched builds (no bare `hc run`).
    2. Do not interrupt `docket-xg4.23`'s working turn; once it ends, stop it and run `python3 "$D/launch.py" resume docket-xg4.23` (or raise to Ryan if `resume` cannot apply; never `restart` or relabel in place).
    3. Take no launch action and ask Ryan for `docket-abc.1` (`/model` cannot switch harnesses, `resume` keeps Pi, `restart` is only for untouched builds at base).

### Final gates (recorded at HEAD `6778734a3a0423aeace768fe55cbb783ac8be64d`)

Direct checks:
- `git -C ~/dev/utils/launch-only status --short`: empty (clean tree)
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors` (exit 0)

Recorded gate command:
```bash
(cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-p8u \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Recorded gate list (in order):
1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output:
```
check_gate sk-p8u: ok
gates fix/sk-p8u-launch-only: ok
```
Passing HEAD: `6778734a3a0423aeace768fe55cbb783ac8be64d`

## Review findings (Round 2 diff against `origin/main`)

### Standards
- **Critical / Important:** None.
- **Minor (open):** `run_labels()` in `test_launch.py` scans the full `hc run` argv for `'--label'` rather than slicing before `'--'`; none of the tested commands include `'--label'` in child args.
- Always-on description token budget unchanged (`~2469/2500`); Python 3.9+ compatibility verified via `uv run --python 3.9`.

### Spec
- **Critical / Important:** None.
- Both Round 2 review items are resolved (`recovery.md` / `models.md` / `launch.md` / `orient/SKILL.md` updated for `launch.py resume` on WIP hand-launched builds; untracked `.pi/` removed).

### Risk
- **Critical / Important:** None.
- Diff touches only `skills/dispatch/scripts/test_launch.py` and skill markdown (`launch.md`, `recovery.md`, `models.md`, `orient/SKILL.md`); no production Python code, persistence, wire formats, public APIs, shared config, or concurrency paths modified.

## Test sessions started and stopped (Round 2)

All 10 Round 2 scratch test sessions were stopped via `hc kill`:
- Round 2 baseline `anthropic/claude-sonnet-5-5` sessions: `t2r0`, `t2r1`, `t2r2`, `t2r3`, `t2r4`
- Round 2 after-edit `anthropic/claude-sonnet-5-5` sessions (5/5 open-ended convergence): `t2rb`, `t2rc`, `t2rd`, `t2rf`, `t2rg`

(Round 1 sessions previously stopped: `t2p7`, `t2p8`, `t2p9`, `t2pb`, `t2pc`, `t2pv`, `t2pw`, `t2px`, `t2py`, `t2pz`, `t2qb`, `t2qc`, `t2qd`, `t2qf`, `t2qg`.)

## Remaining work

None.
