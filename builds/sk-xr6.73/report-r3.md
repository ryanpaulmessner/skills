# sk-xr6.73 — Keep linking when Docket cannot declare

## What changed

`python3 scripts/link.py --apply` now installs the skill links before checking the Docket contract. If the check fails, the links stay installed, any existing declaration is preserved, and the command exits nonzero with `link: launcher not declared: …` on stderr. A successful check still writes the same atomic declaration, including verified issue-chat support. The dry run is unchanged. The README documents the order and exit behavior.

## Evidence

- Red on `1fae6a92da9d7bf490d120e787e807126abcfdcf`: with only the tests changed, `nice -n 19 python3 scripts/test_link.py` failed both new cases on `missing skill link at …/home/.agents/skills/dispatch`.
- Green after moving the check: the same command passed 4 tests. The incompatible-contract case now verifies the links in both harnesses, the diagnostic and nonzero exit, and the unchanged previous declaration. With an empty PATH, the real link command still creates both links, prints the diagnostic, exits nonzero, and writes no declaration. Both cases use a temporary HOME.
- `nice -n 19 python3 skills/dispatch/scripts/test_docket_contract.py` passed 8 tests. `python3 skills/dispatch/scripts/docket_contract.py check` exited 0 against installed Docket and printed `Docket consumer contract v1: compatible with Dispatch`. No live declaration was written.
- `docket check` returned valid with no errors and existing ticket warnings. The first standalone commit attempt hit transient Docket checkout lock contention (`operation would block`); the same command succeeded on retry without bypassing the hook.

## Review notes

Reviewed against the brief base `a9b49541994a7e335aed367797a8d0818e29dcbd`; round 2 evidence for the unchanged contract code is in `report-r2.md`.

- **Standards: Ready.** The declaration step is a small post-link block. It does not change the existing link and prune logic. Both Python 3.9 suites passed. No open findings.
- **Spec: Ready.** The two failure cases now perform the link operation while reporting that the declaration was not written. The successful apply still writes the existing issue-chat shape, leaves `guard-hook.json` alone, and the dry run writes nothing. No open Skills findings.
- **Risk: Important finding fixed.** Missing or incompatible Docket no longer prevents skill updates. The two CLI regressions are level-4 evidence for both link creation and declaration safety. Scripts that treat any nonzero status as failure still see the declaration failure, as required. The separate Docket installer dependency remains: the local reader still rejects the issue-chat declaration shape (see the direct reader probe in `report-r2.md`). Wait for the compatible reader before merge/apply; no desktop issue-chat launch or live installer run was attempted.

## Commits and final gates

Implementation: `1fae6a92da9d7bf490d120e787e807126abcfdcf`. Round 3 fix and passing HEAD: `887b89dae0c01fe27d2fe8821a7c9b34f2b5a147`. Worktree clean. Gate terminal `t7fm` finished with exit 0:

```text
check_gate sk-xr6.73: ok
gates feat/sk-xr6.73-contract-v1: ok
```

`builds/sk-xr6.73/gates.json` records all seven exits as 0 at that exact HEAD, with cached tracking base `266636464f23f8ffa0b63c234d92f09308ee1f70`. The worktree branch was not rebased or merged. Exact invocation from `~/dev/utils/skills` in `t7fm`:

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
