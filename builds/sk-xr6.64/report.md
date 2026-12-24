# sk-xr6.64: Recovery resume states

## Changed

`skills/dispatch/scripts/validate_result.py` now reads `factory/factory.yaml`’s `x-runner` when validating a recovery `resume` result. It reuses the stdlib YAML parser the validator already imports for verdicts, so one file read replaces the handwritten allowlist without adding a dependency. The runner still owns transition guards. Verdicts, answerer results, and non-resume recovery outcomes do not read the manifest.

`skills/dispatch/scripts/test_validate_result.py` exercises both design-question states through the CLI. The drift test renames a state in a temporary copy of the factory manifest and checks that the CLI accepts the new name and rejects the old one. The existing unknown-state test still passes.

## Evidence

- Red: `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py -k test_resumes_at_filing_design_question` failed before the fix: `1 != 0 ... resume_at must name a runner state`.
- Green at final HEAD: `cd /tmp && python3 -m unittest discover -s ~/dev/utils/sk-xr6.64-recovery-states/skills/dispatch/scripts -p test_validate_result.py -v` ran 14 tests, `OK`. This includes the sk-xr6.59 owner-outcome tests integrated from main.
- `git diff --check` passed; the diff against updated base `bc7d9a408676549efa7047d61cb4af31eeca9c5f` is confined to the two allowed files. The worktree is clean.

## Review notes

- **Standards — Ready.** No findings. The validator reuses the existing parser and keeps shape checks at the config boundary. No transition logic was added.
- **Spec — Ready.** No findings. Both ticket states round-trip unchanged, unknowns are refused, and the CLI follows additions or removals from the manifest. Live transition handling belongs to the runner and was not exercised here.
- **Risk — Ready.** No open findings. Resume validation now depends on the manifest that ships with the validator checkout. The isolated CLI tests run from outside the checkout and prove lookup is relative to the script, not the working directory. Verdict, answerer, and non-resume recovery tests passed. No persistence or output shape changed in this patch.

## Commits and final gates

- Implementation: `a22083bf8114b68bc524372b21373fb4f96abaa7`.
- Passing HEAD: `046350e2f540f7af20bd66b9005b82c44f035b26`, after the coordinator-directed merge of local main at `bc7d9a4`.
- Initial gate `t60y` failed in `test_gate_timeout_kills_process_group` (`ProcessLookupError not raised`), the expected old-base gate-supervisor mismatch. See `gate-fail-1.log`. The rerun used the same commands after the merge. No changes were made to `closeout.py` in the ticket patch.
- Final gate `t61d` exited 0: `check_gate sk-xr6.64: ok`, `gates fix/sk-xr6.64-recovery-states: ok`. `gates.json` records exit 0 for each command, in order:

```sh
python3 scripts/check.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No remaining build work. The coordinator owns publication and the re-gate after merging the current main. No browser checks or test-agent terminals were required.
