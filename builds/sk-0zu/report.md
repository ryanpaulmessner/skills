# Report: sk-0zu

All parts of `sk-0zu` are complete, verified, and committed on `fix/sk-0zu-design-pack-path`.

## What changed

- `skills/dispatch/scripts/closeout.py` (`check_copied_documents`): when `docket check --all --json` reports `not a document layout path` for a stray `builds/<ticket>/design-pack.md`, append `(move it under builds/<ticket>/evidence/)` to the refusal message while preserving the original error prefix and rollback behavior.
- `skills/dispatch/scripts/test_closeout.py`:
  - `test_publish_accepts_design_pack_under_evidence`: verifies `closeout.py publish` succeeds with `builds/x-1/evidence/design-pack.md` present, preserves the local file, and does not copy `evidence/` into the PR branch.
  - `test_publish_refuses_stray_design_pack_with_evidence_hint`: verifies `closeout.py publish` refuses a stray `builds/x-1/design-pack.md` with `not a document layout path` and `builds/x-1/evidence/`, rolling back cleanly (`git status --short == ''`).
- `skills/dispatch/brief-template.md` (line 16): updated the `Design round: mockups only` standing rule to direct `design-pack` views to `{repo}/builds/{ticket}/evidence/design-pack.md` (and any extra views under `{repo}/builds/{ticket}/evidence/`).
- `skills/design-pack/SKILL.md` (line 12): updated the labelled-ticket mockup round instruction to save the pack at `builds/<ticket>/evidence/design-pack.md` (and any extra views under `builds/<ticket>/evidence/`).
- `skills/dispatch/scripts/test_launch.py`: added `test_design_round_brief_names_evidence_path` verifying a prepared brief names `{repo}/builds/demo-1/evidence/design-pack.md` and no longer says `under {repo}/builds/demo-1/ `.
- `skills/dispatch/closeout.md` (step 3): inspected; does not name a design-pack location, so left unchanged.

## Commit SHAs

- `e0246b82dccc6fc99eb83ec27bb2b0a232b5df1a` — `fix(dispatch): hint evidence/ for stray design-pack.md in publish`
- `366d65f45852fcb1bafcd3f022dde605c4ac90a6` — `fix(dispatch,design-pack): put design-round design-pack under evidence/`

Branch: `fix/sk-0zu-design-pack-path` (base `80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59`).

## Evidence

### TDD (both seams)

1. **`test_closeout.py`**:
   - **RED**: `python3 -m unittest skills.dispatch.scripts.test_closeout.CloseoutTest.test_publish_accepts_design_pack_under_evidence skills.dispatch.scripts.test_closeout.CloseoutTest.test_publish_refuses_stray_design_pack_with_evidence_hint`
     - `test_publish_accepts_design_pack_under_evidence` passed; `test_publish_refuses_stray_design_pack_with_evidence_hint` failed with `AssertionError: 'builds/x-1/evidence/' not found in '...failed at documents x-1: builds/x-1/design-pack.md: not a document layout path; docket doc path <kind> x-1...'`.
   - **GREEN**: `python3 -m unittest skills.dispatch.scripts.test_closeout.CloseoutTest.test_publish_checks_copied_paths_before_staging skills.dispatch.scripts.test_closeout.CloseoutTest.test_publish_accepts_design_pack_under_evidence skills.dispatch.scripts.test_closeout.CloseoutTest.test_publish_refuses_stray_design_pack_with_evidence_hint` → `Ran 3 tests in 1.225s — OK`.
2. **`test_launch.py`**:
   - **RED**: `python3 -m unittest skills.dispatch.scripts.test_launch.LaunchTest.test_design_round_brief_names_evidence_path`
     - Failed with `AssertionError: '/tmp/.../ticket repo/builds/demo-1/evidence/design-pack.md' not found in '# Brief: demo-1...'`.
   - **GREEN**: `python3 -m unittest skills.dispatch.scripts.test_launch.LaunchTest.test_design_round_brief_names_evidence_path` → `Ran 1 test in 0.170s — OK`.

### `writing-for-agents` live Pi test sessions (`anthropic/claude-sonnet-5-5`)

- **Baseline failure**: Agents running a design round read `skills/dispatch/brief-template.md` and `skills/design-pack/SKILL.md` and wrote the design pack and extra views directly under `{repo}/builds/{ticket}/` (never `evidence/`), and could not determine the literal filename `design-pack.md` (defaulting to `<spec-slug>.md` or `<slug>.design.md`).
- **Form chosen**: Positive recipe naming the exact target file `{repo}/builds/{ticket}/evidence/design-pack.md` and directory `{repo}/builds/{ticket}/evidence/` in both `brief-template.md` line 16 and `design-pack/SKILL.md` line 12.
- **Before (baseline, 5 fresh read-only Pi sessions)**: **0/5** converged on `evidence/design-pack.md` (all 5 chose `~/dev/app/builds/demo-42/` directly and hedged on the filename).
  - Terminals (all stopped with `hc kill`, exit 0): `t2q0`, `t2q1`, `t2q2`, `t2q3`, `t2q4`.
- **After (post-edit, 5 fresh read-only Pi sessions)**: **5/5** converged on `~/dev/app/builds/demo-42/evidence/design-pack.md` for the pack and `~/dev/app/builds/demo-42/evidence/` for extra view files, while keeping per-option PNGs in `.pi/design/demo-42/NAME/FILE.png`.
  - Terminals (all stopped with `hc kill`, exit 0): `t2qh`, `t2qj`, `t2qk`, `t2qm`, `t2qn`.
- Scratch `.pi/jev-lens.log` produced by the test sessions was removed before final gates (`git status -sb` clean).

### Final gates

- Command:
  `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0zu --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')`
- Passing HEAD: `366d65f45852fcb1bafcd3f022dde605c4ac90a6`
- Output:
  ```
  check_gate sk-0zu: ok
  gates fix/sk-0zu-design-pack-path: ok
  ```
- Recorded in `builds/sk-0zu/gates.json`:
  1. `python3 scripts/check.py` — exit `0`
  2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — exit `0`
  3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` — exit `0`

### Not verified

None.

## Review findings (against `80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59`)

- **Standards**: 0 findings (0 Critical, 0 Important, 0 Minor). All 5 touched files are within allowed scope and clear of sibling branches (`sk-p8u`, `sk-81o`). Python 3.9+ verified, `scripts/check.py` passes with 0 errors, tests exercise public CLI seams, and skill-text wording follows `writing-for-agents` positive-recipe form proven 0/5 → 5/5 in live Pi sessions.
- **Spec**: 0 findings (0 Critical, 0 Important, 0 Minor). Matches every requirement of `sk-0zu`: design-round pack path set to `{repo}/builds/{ticket}/evidence/design-pack.md` in `brief-template.md` and `design-pack/SKILL.md`, `closeout.md` verified not to name a location, `closeout.py` refuses stray `builds/<ticket>/design-pack.md` with an `evidence/` hint, both test seams covered, and docket document kinds plus `.pi/design/` / `pr-assets` flow left untouched.
- **Risk**: 0 findings (0 Critical, 0 Important, 0 Minor). No persistence, wire format, public API, shared config, or concurrency changes. Refusal hint is narrowly gated to `builds/<ticket>/design-pack.md` with `not a document layout path`.
  - Informational observation (pre-existing, out of scope for `sk-0zu`): 4 of 5 post-edit Pi sessions noted tension between line 7 ("Work only in `{worktree}`") and line 16 writing design-pack views to `{repo}/builds/{ticket}/...`, though all 5 followed the literal `{repo}/builds/{ticket}/evidence/design-pack.md` path.

## Remaining work

None.
