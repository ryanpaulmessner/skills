# sk-xr6.73 — Contract after ranked slot redemption

All seven gates passed at `184bbe892640be9cc29a3c2bbdd9af9adaef34d3`. The live check still refuses the installed Docket because its contract omits four row IDs. The coordinator confirmed this refusal is expected pending docket-nwi.54. No real declaration was written.

## Changes

- `5edc46edec392c8ea90428b50af637438af7f11a`: authorized local merge of `origin/main` (`6bf2d4296d6d7597ceab3854a832d8de1e998051`), no conflicts. The previous publish had already brought in PR 339.
- `e22e06827b7c1581cd0d5f9739efd7df2f0c0be5`: checked the new capacity row IDs, both redemption reply shapes, and stalled board fields, including nested admission data. Extended the source scan for the common identity helper and per-command reply paths. No changes to `launch.py`.
- `184bbe892640be9cc29a3c2bbdd9af9adaef34d3`: removed the obsolete per-ticket dictionary read from `go-state.py`’s legacy `skipped` string list after Docket clarified the wire format. Kept the global pull-read skip and separate `skipped_builds[]` logic. The source scan still detects an accidental return of that dictionary read.

## Evidence

After the final gate, `python3 skills/dispatch/scripts/docket_contract.py check` exited 1 with exactly:

```text
docket-contract: capacity.granted[]: missing field(s): id
capacity.launching[]: missing field(s): id
slot redeem.launch: missing field(s): id
slot redeem --self: missing field(s): id
```

- Reproduced the failing drift assertion at the merge head. The fake-Docket tests failed before the fix because declarations succeeded even when any one of the four required IDs was absent. The nested `admission.id` does not replace a row's `id`.
- Removing the unsupported `stalled.skipped[]` object fields from the fixture first produced a CLI refusal. Removing them from the declared list while the code still read them failed the drift test. Both passed after removing the dictionary read. The global-skip test now uses two real string notes.
- `nice -n 19 python3 skills/dispatch/scripts/test_docket_contract.py`: 10 passed; `nice -n 19 python3 scripts/test_link.py`: 4 passed; `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py -k skip`: 3 passed. The positive contract fixture includes the four proposed row IDs, not the unmodified live contract. Main checkout `docket check`: valid, no errors, 22 warnings.

## Review notes

- **Standards:** Reviewed the ticket changes against `a9b49541994a7e335aed367797a8d0818e29dcbd`, separating the incoming main changes and coordinator records. Both interpreter suites passed. No open findings. The scan checks known literal read patterns; it is not a general data-flow analyzer.
- **Spec:** Fixed the Important drift finding without relaxing equality. The scan now distinguishes terminal and self redemptions, grant and launching row identities, and the different stalled sources. A mutation of the nested admission tip in a parsed copy reported both redemption paths. Docket's legacy strings and the modern skipped-build rows have separate coverage. No remaining Skills edits identified.
- **Risk:** The live refusal is intentional, not a successful deployment. Before declaring from the permanent checkout, install Docket with the four IDs and verify the live check exits 0. Also verify the Docket installer accepts the issue-chat declaration: the local `scripts/consumer_contract.py` still checks for exactly one pair as of this report. The direct reader probe in `report-r2.md` returned `None`. No Docket repo changes, desktop test, real install, or issue-chat launch here.

## Final gates

The first gate terminal `t7mh` exited 0 before the coordinator's follow-up. After the string-only change, terminal `t7pf` exited 0 and printed:

```text
check_gate sk-xr6.73: ok
gates feat/sk-xr6.73-contract-v1: ok
```

Worktree clean. `builds/sk-xr6.73/gates.json` records all seven exits as 0 at `184bbe892640be9cc29a3c2bbdd9af9adaef34d3`, tracking base `6bf2d4296d6d7597ceab3854a832d8de1e998051`. Exact invocation from `~/dev/utils/skills`:

```sh
nice -n 19 env TMPDIR=/var/tmp python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.73 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

No interactive test terminals were started.
