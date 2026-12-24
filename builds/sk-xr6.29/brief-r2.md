# Brief: sk-xr6.29

## This build
- Ticket: sk-xr6.29
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.29-sweep-allowlist on feat/sk-xr6.29-sweep-allowlist
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.29-sweep-allowlist
- Base: fb7df03363a56ce4b9170a3a1d6497eb190db33b
- Report: ~/dev/utils/skills/builds/sk-xr6.29/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The worktree sweep stops keeping old build worktrees only because they hold known-disposable leftovers. On 2026-12-20 sk-6us's dry run across skills, docket and dotfiles kept 136 worktrees, 99 of them for "untracked or ignored files". Many of those files are probably build leftovers (Pi session folders, `__pycache__`, `node_modules`, preview data). The sweep gets a short declared allowlist of disposable untracked or ignored paths, and its dry run shows what each kept worktree holds so the owner can choose that list.


## This round
Phase 2. Owner decision on docket question sk-q-8615b0f093b9a0e6: **all three** — `__pycache__`, root `.pi/`, and docket's root `target/`. Implement the allowlist with the limits you proposed in Phase 1:

- `**/__pycache__/**/*.pyc`: only ordinary `.pyc` files under a real `__pycache__/` directory; unexpected names, symlinks and nested repositories still keep the worktree.
- Root `.pi/**`: only a real, wholly untracked directory at the worktree root.
- Root `target/**`: only when it is a real, ignored, wholly untracked directory and the worktree root has `Cargo.toml`. No other `target/` paths.

The allowlist is one declared table in `worktree_sweep.py` with a reason per pattern. A worktree whose untracked and ignored entries all match it no longer keeps for `untracked or ignored files`; it then goes through the remaining rules as before (merged, idle, not recorded or ended). Any other untracked entry still keeps it. The dry run keeps listing the groups.


## Read first
- `docket show sk-xr6.29` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/worktree_sweep.py`: `RULES` (line ~34, the `untracked` keep), `decide`, `inspect` (line ~194, where `untracked` is set), `sweep` and its printed lines.
- `skills/dispatch/scripts/test_worktree_sweep.py`.
- `skills/dispatch/recovery.md` → Sweep old worktrees.
- `closeout.py`: which runtime directories retire already treats as disposable (search for the runtime cleanup retire does), so the two lists agree or the difference is explained.


## Tickets
sk-xr6.29

## Skills
- Use `tdd` at the CLI seam: `worktree_sweep.py` on real Git fixtures in `test_worktree_sweep.py`.
- First test red: a dry run on a fixture worktree kept for untracked files prints those files grouped by path pattern (for example `**/__pycache__/`, `.pi/`, `node_modules/`, other) with counts.


## Decisions already made
- This build has two phases. **Phase 1:** add the grouped listing to the dry run; run it on this machine (`python3 skills/dispatch/scripts/worktree_sweep.py` on the skills, docket and dotfiles main checkouts, dry run only); propose an allowlist from what it shows; then stop and report the grouped results and your proposed list. The coordinator will put the list to the owner as a question. **Do not** fill in the allowlist before the owner's answer comes back in a round. **Phase 2** (next round): add the agreed list and its tests.
- The allowlist is one declared table in `worktree_sweep.py` (path patterns, one reason each). A worktree whose untracked and ignored files all match it counts as clean for the `untracked` rule; any other untracked file still keeps it.
- Allowlisted files are discarded only by an `--apply` removal that is otherwise eligible. Keep rules for tracked changes, unpushed commits and live terminals are unchanged.
- Never run `--apply` on this machine.


## Scope and boundaries
- **Allowed:** `worktree_sweep.py`, `test_worktree_sweep.py`, `recovery.md` → Sweep old worktrees.
- **Off limits:** `closeout.py`, `launch.py`, docket, and every real worktree's files (read-only dry runs only).
- **Sibling work:** sk-xr6.30 may run beside you in `worktree_sweep.py` (the `--move` path for recorded worktrees). Keep your diff to the untracked rule and the dry-run listing. sk-xr6.72 and sk-xr6.73 are in other files.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- Fixture tests on real Git: a worktree holding only each allowed kind is removed under `--apply`; one with any other untracked file, a symlinked `.pi`, a tracked file under `.pi/`, a non-root `.pi/`, a `target/` without `Cargo.toml` or a non-ignored `target/` is kept; the existing keep rules still hold.
- A fresh dry run (no `--apply`) on the skills, docket and dotfiles main checkouts, with before/after counts of removals and keeps in the report.
- These gates pass at the final head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.29 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.29-sweep-allowlist. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
