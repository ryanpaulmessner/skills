# sk-mar build report

## What changed

- `skills/dispatch/scripts/closeout.py:510` compares the merged and tested Git tree IDs. If the merge changes the tree, `publish` reruns every gate before pushing. A failed rerun leaves no passing receipt. A fresh receipt names the gated tip and has no `tested` field.
- The existing documents-commit exception remains. `closeout.py:732` records only exact changed paths that the documents step wrote. `gate_record` (`closeout.py:1026`) refuses a reused pass when the tested commit is missing or when a tree difference falls outside those paths. There is no folder-wide exception and no change to the approval rule or merge guard.
- Updated `skills/dispatch/closeout.md` and the merge-approval verifier, including a mutant that removes the path check.

## Evidence

- Red: before the fix, the clean-merge regression expected exit 1 but got exit 0 and printed `push feat/demo: ok`. The successful-merge regression also showed only one gate execution instead of two.
- Green: eight focused closeout tests passed. The tests cover a clean merge that breaks a gate and pushes nothing, a changed merge that passes and writes a fresh receipt, unchanged-tree reuse with the documents exception, and approval rejecting an unlisted file beside the allowed documents. Approval also rejects a tree object used in place of a tested commit.
- The three launch failures seen on the original base were sk-uzq. Per coordinator direction, merged `178f10d` (includes PR 238) without changing launch or its tests. Both full dispatch suites passed at the resulting head.

## Review findings

- **Standards — Ready.** The change stays within the existing publish steps and the allowed docs and verifier files. `git diff --check 178f10d...HEAD` passed.
- **Spec — Ready.** The CLI tests exercise the three requested publish cases and both directions of the exact-path documents exception. The moved-base rerun test remains green. No live forge or browser test was needed.
- **Risk — Ready.** A carried receipt is usable only when its Git tree difference fits the exact recorded document paths. The real Git/CLI test rejects an unlisted sibling path; the verifier catches removing that check. Older carried receipts that differ without a path list now require a fresh publish. Ordinary receipts do not need the new field. The hand-copied docket approval model's sync pin predates docket approval-carry changes; the coordinator was notified for separate verifier maintenance. This build did not change or re-certify docket's approval behavior.

## Final gate

Implementation commit: `5d32e461852191da469f5c7e636cea5be7631d1a`. Passing merged HEAD: `9c97c6a8fed7ae4203444cc886d79f0cb1581265`. Worktree clean. No push or PR.

Ran from `~/dev/utils/skills` (the gate wrapper runs each check in `~/dev/utils/mar-gate-reuse`):

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-mar \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/mutants.py' \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
```

```text
check_gate sk-mar: ok
gates fix/sk-mar-gate-reuse: ok
```

`builds/sk-mar/gates.json` records exit 0 for all five commands at that HEAD and has no `tested` field. `docket check` also returned `valid: true` with no errors. No build work remains. Finished command terminals for coordinator cleanup: `t31d`, `t31g`, `t31h`. No child agent sessions started.
