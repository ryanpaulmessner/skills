# sk-gu6 — Pi approval guard

Branch `feat/sk-gu6-approvals-guard`, base `b79bd794e86026fdda2f88609f66b86539f40692`.

- `4d46b7257aff54a12d7a7ea4349aa9e3492d1b02` — Pi file and Bash destination checks, regression tests and live probe.
- `47343e44ada7bafc4358b4f4fd9193a84df0f37c` — review fixes: symlink traversal, shell wrappers and cd for reads.

`pi/house-guard/index.ts` runs `check-file.py` before both shared Bash hooks and before the existing file_write check. Approval refusals do not depend on the installed hook version. No docket or hook edits. The named docket spec was absent in the main checkout; `../docket-approvalrecord/docs/specs/pull-approval.md` option B and owner decisions agree with the ticket. No hc terminals started. Pre-existing untracked `.pi/` untouched.

## Evidence

Red: 42 new refusal failures, plus an existing merge test expecting missing-selector wording before the installed hook checks the head pin. Kept bare merge blocked and tested missing selector with a valid pin. A separate Git metadata directory test caught `deep/../record` being normalized before symlink traversal (one red); fixed and reran.

Final gates (exit 0):

- `nice -n 19 node pi/house-guard/test.ts`: 288 ok, `all ok`.
- `nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- Main checkout `nice -n 19 docket check`: `{"valid":true,"errors":[],"legacy_skipped":28,"warnings":["sk-77y: claimed, nothing running"]}`. Sibling warning for coordinator.
- `git diff --check b79bd794e86026fdda2f88609f66b86539f40692...HEAD`: clean.

## Try it

From the feature checkout run `python3 pi/house-guard/live.py`. This uses a disposable home, Git repo, and loopback model fixture, not a live approval store. Actual Pi output:

```
refused .git/docket/go/demo-1: BLOCKED: docket-owner.py: Docket: ask the owner through a docket question.
allowed notes.md: Successfully wrote to notes.md
refused .git/docket/approvals/demo/42/head.json: BLOCKED: docket-owner.py: Only the docket window writes approvals. The owner approves on docket's Pull requests tab.
```

## Standards

No outstanding findings. Four allowed files only. Test PATH isolation now includes pinned shfmt in both scratch setups. File contents are not needed or passed to the path checker.

## Spec

Fixed important findings: `index.ts` target normalization lost symlink-before-`..` traversal; `check-file.py` shell visitor missed `env bash -c` and treated cd for a read as a write. Regression cases pass. Both stores tested from a real linked worktree, including dangling aliases and directory creation. No outstanding acceptance failures.

## Risk

Real Pi level 5: tool preflight refused the approval and left no record while ordinary writes succeeded. Level 4: old owner, push, merge and lint checks still run; malformed shell fails closed. `check-file.py:shell` now needs shfmt for every Bash call. Conservative unknown-command checks can refuse read-only commands outside the recognized reads. Static preflight is not filesystem isolation: arbitrary dynamically constructed paths, opaque programs and concurrent path swaps are not covered by the named-path contract. No assessment of docket's merge authorization or the future Claude hook implementation.

## For dotfiles

Add an unconditional rule to `docket-owner.py:file_write` and the Bash PreToolUse path (`block-dangerous-shell.sh` / `docket-owner.py`), before any configured-repo, literal-keyword or scratch exemptions. Refuse creation, replacement, deletion or modification of either directory itself or any descendant:

1. `<git common dir>/docket/approvals`, determined with `git -C <nearest existing parent of target> rev-parse --path-format=absolute --git-common-dir`, stripping inherited GIT_* variables. Include linked worktrees and separate metadata directories.
2. `$XDG_DATA_HOME/docket/approvals` (default `~/.local/share/docket/approvals`).

Check normalized and symlink-resolved paths including missing tails and the parent directory entry. For Bash inspect shfmt simple commands, redirects and nested commands with cwd changes, including `>`, `>>`, tee, cp, mv, rm (absolute too), mkdir, touch, ln, install, sed -i, inline programs and unknown commands naming protected paths. Allow reads like cat, ls and jq unless redirected there. Fail closed on checker failure. Surface a distinct refusal through the wrapper rather than the generic question text: `Only the docket window writes approvals. The owner approves on docket's Pull requests tab.` No change required in the staged-diff hook.

Remaining: coordinator publication and close-out; dotfiles needs the independent Claude-side rule before docket cutover. No push or PR from this build.
