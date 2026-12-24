## Summary

`retire`: verify and remove direct children and build → sweep independent scratch sessions → remove worktree and branch.

The premise was mostly wrong. The base already removed finished direct children and finished scratch sessions for the primary ticket across spaces. The coordinator removed today's sessions by hand before retire ran. There was no demonstrated failure to remove them.

The separate sweep now covers `--also` tickets unless `--only-primary` is set. It names live independent sessions and leaves them running, reports lookup or removal failures, and lets retire continue. Direct-child handling is unchanged: a live child still blocks retirement because stopping the build can stop its children.

## Evidence

- **Before:** Both original scratch tests passed on `dba5f5c`. Three new CLI cases failed: live `t5` and an unreadable filtered listing each blocked preflight, and secondary-ticket `t3` remained.
- **After:** All three passed on `cd204ea1a26cc6e5485cfef3b3c5a01210a988c2`. The mixed case removed `t3 t4` after `t2 t1`, reported live `t5`, and kept unrelated `t6 t7`.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 386 tests, OK. `docket check`: valid, no errors.
- Real `hc ls --all --label scratch=1 --label ticket=sk-b48 --json` excluded build `t2b1`; changing only the ticket returned no matches. Both probes **t2b2** and **t2b3** remain `finished` with both labels. They are direct children of `t2b1`, so this retire should remove them in the existing child step, not the new sweep.
- No interactive trial: coordinator cleanup only. Real removal is reserved for the coordinator.

## Merge Danger

**Door:** two-way for the code; removed terminal history cannot be restored.

**Blast Radius:** dispatch

The sweep trusts both labels, not names. A wrongly labelled finished session for a covered ticket could be removed. A failed lookup can leave a session behind with a diagnostic.

## Review notes

- Standards: ready. The new effect uses the existing retire plan and CLI test seam. No findings.
- Spec: ready against sk-b48 and the coordinator's clarified direct-child exception. No findings.
- Risk: ready. Six focused CLI tests passed after commit, including changed labels at `hc get`, live child refusal and wrong build ownership. The sweep rechecks address, labels and finished state before `hc rm` and never calls `hc kill`. Real deletion and concurrent relabelling between `get` and `rm` were not exercised.
