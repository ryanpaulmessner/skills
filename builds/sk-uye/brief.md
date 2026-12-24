# Brief: sk-uye

## This build
- Ticket: sk-uye
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/uye-eval-py39 on fix/sk-uye-eval-py39
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): uye-eval-py39
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-uye/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The code-review eval tests pass on Python 3.9 as well as the current Python, like the rest of the house scripts.


## Read first
- `docket show sk-uye` in the main checkout.
- `evals/code-review/`: `README.md`, `runner.py`, `test_runner.py` (HookProof).
- The hooks HookProof runs, in `~/.claude/hooks/`. They're read-only here, because dotfiles owns them.
- The repo's `CLAUDE.md` rule that house scripts need Python 3.9 or later.


## Tickets
sk-uye

## Skills
`diagnosing-bugs`: reproduce first with `uv run --python 3.9 --no-project python -m unittest discover -s evals/code-review`. Three HookProof tests fail, and they failed at ae5a2f2 too. Find the 3.9 difference, which may be in the runner, the test, or a hook (for example syntax newer than 3.9, `str` methods, or `subprocess` arguments), and paste the failing assertion.
- If the cause is in `evals/`, fix it there.
- If it's in a dotfiles hook, don't edit it. Report the hook, the line, and the exact fix for dotfiles' coordinator.


## Decisions already made
- Add the 3.9 run to the eval's gate list in its README.
- No version-specific skips.


## Scope and boundaries
Allowed: `evals/code-review/` (`runner.py`, `test_runner.py`, `README.md`).

Off limits: dotfiles hooks (report instead) and the other evals.

No running sibling touches `evals/`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Both runs pass, or the cause is in dotfiles and is reported with its fix.
- Gates:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s evals/code-review`
  - `uv run --python 3.9 --no-project python -m unittest discover -s evals/code-review`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-uye --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/uye-eval-py39. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
