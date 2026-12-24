# sk-xr6.67 — Retire published builds abandoned before merge

## Changed

`closeout.py retire --keep '<reason>' --abandon` now retires a build with a closed, unmerged PR or no PR, after confirming every local commit is reachable from a branch advertised by origin. An open PR or any unpublished commit stops cleanup; the unpublished-commit refusal lists the commit IDs. Successful retirement removes the worktree and compare-deletes the verified local tip. It leaves the remote branch, existing asks and holds alone. The existing merged, unchanged-build and design paths remain in place. Updated `skills/dispatch/closeout.md` and `skills/dispatch/recovery.md`.

Commit: `885f71fe005f2fa4b2b376c030088fbcd44b9940` on `fix/sk-xr6.67-abandon-closed-pr`.

## Evidence

- **Red:** In `skills/dispatch/scripts`, `python3 -m unittest test_closeout.FactoryStageTest.test_retire_keep_abandon_removes_a_published_branch_with_a_closed_pull` reproduced `refused at check_retire x-1: need a MERGED pull request for feat/demo into main` (exit 2 instead of 0). It passed after the fix.
- **Green:** In the same directory, `python3 -m unittest test_closeout.FactoryStageTest -k abandon` ran 14 tests, all passing. The CLI fixtures use real Git worktrees and bare origins with fake `gh`. They cover closed PR, no PR, open PR despite a newer closed result, unpublished commits, stale tracking refs and linked code repos. Existing abandon test bodies are unchanged.
- **Mutation checks:** Pretending there were no unpublished commits made the safety test fail because retirement succeeded. Looking for an open PR only in the first result made the open-PR diagnostic test fail. Both mutations were reverted before the green run.

## Review notes

- **Standards — Ready.** Keeps the retirement effect plan and uses its existing compare-and-delete operation. No Critical or Important findings remain.
- **Spec — Ready.** All three required acceptance cases pass; the remote branch survives successful cleanup. Existing retirement and abandon tests passed in the full suites. No Critical or Important findings remain.
- **Risk — Ready.** The safety fact is that stale local tracking refs cannot authorize deletion. CLI proof (level 4): the test leaves the stale ref in place with a narrow fetch refspec, removes the branch on the bare origin, and verifies refusal leaves both the worktree and local tip intact. The linked-repo test also confirms that the proof and deletion use the code checkout, not the ticket checkout. The local tip is checked again before worktree removal and pinned for deletion. The GitHub and origin checks are snapshots; concurrent changes on the hosting side after preflight are not locked by this command.
- **Not verified:** No live GitHub PR or real abandoned build was touched. No browser checks apply.

## Final gates

Ran `closeout.py gate sk-xr6.67` from the main checkout in Herdr terminal `t615` (`scratch=1`, `ticket=sk-xr6.67`), at nice 19. Terminal exit 0, with output:

```text
check_gate sk-xr6.67: ok
gates fix/sk-xr6.67-abandon-closed-pr: ok
```

`builds/sk-xr6.67/gates.json` records exit 0 for each exact command below, on HEAD `885f71fe005f2fa4b2b376c030088fbcd44b9940` against base `bc7d9a408676549efa7047d61cb4af31eeca9c5f`:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

## Remaining

No implementation work remains on this base. Per the coordinator message, I did not merge the moved main tip (`c9f75b8`); publish will integrate and re-gate. No child agent or preview sessions were started. The finished gate terminal `t615` is left for coordinator close-out.
