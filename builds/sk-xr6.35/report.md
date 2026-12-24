## Changed

- `skills/dispatch/scripts/closeout.py`: `retire <ticket> --spec-epic` retires a merged single-ticket spec build after `to-tickets` converts its ticket into an epic. It verifies that the epic isn't closed and has an unfinished direct child, clears the merged PR's hold if present, and runs the usual cleanup without closing the epic or setting another hold. It logs `close-out → end` on the existing graph. Merged-branch deletion is unchanged (`git branch -d` for the default checkout).
- `skills/dispatch/scripts/test_closeout.py`: CLI regressions using real git and fake docket, hc and gh. The success case checks removal of the worktree, branch and terminal, an open epic with no hold, and only allowed stage edges. Ordinary code `--close` and `--keep --waits-on` still pass. An epic with children but no spec-mode selection follows the old path, including docket's hold refusal. Explicit mode refuses a code ticket, a no-PR build, and an epic with no unfinished direct child.
- `skills/dispatch/closeout.md` step 8 names the command and when to select it.

**Why an explicit mode:** In a scratch docket repo, `show --json` exposed `type: epic` but returned no children; `ls --json` exposed each child's `parent` and `status`. Neither establishes which build supplied the spec. The coordinator supplies that fact by selecting `--spec-epic`; the CLI checks the rest. The scratch hold probe returned `hold requires a ready approved ticket`, and scratch `docket stage` accepted both `close-out` and `end` on the converted epic.

## Evidence

- The old CLI path reproduced `hold requires a ready approved ticket`, leaving the worktree in place. The regression `PYTHONPATH=skills/dispatch/scripts python3 -m unittest -v test_closeout.FactoryStageTest.test_retire_merged_spec_epic_keeps_the_epic_open` was red before the flag (exit 2; no spec retirement form) and passed after. The focused run passed six CLI cases plus the separately run no-PR refusal. `retire --help` lists the new mode, and five reference lookups in close-out step 8 passed.
- `docket check` in the ticket checkout reported `valid: true`, no errors, and unrelated existing ticket warnings. `git diff --check` found no whitespace errors.
- Commit and passing HEAD: `d152f3ef3d2d099138458de175a5a83c3e676998` (base `498a41ffc0e6eb25a355b615c928dbaaec40a7c2`). Gate terminal `t4v0` exited 0; no test-agent terminals were started.
- From the main checkout, the gate ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.35` with these exact `--gate` values, in order. `builds/sk-xr6.35/gates.json` records exit 0 for all five at the commit above:
  1. `python3 scripts/check.py`
  2. `python3 .claude/skills/verify-factory-stage-log/check.py`
  3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  4. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  5. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final gate output:

```text
check_gate sk-xr6.35: ok
gates fix/sk-xr6.35-spec-epic-retire: ok
```

## Review findings

- **Standards — Ready.** No Critical or Important findings. The new mode reuses the declared retirement flow without adding a stage or changing the graph. Validation is at retirement preflight. No broader helper or refactor introduced.
- **Spec — Ready.** No gaps found. Matches the chosen explicit-mode path, documents responsibility for child provenance, and preserves code retirement and docket hold rules. Browser behavior is out of scope.
- **Risk — Ready.** No Critical or Important findings. Proof level 4: the CLI regressions exercise real worktree and branch deletion only after the existing merge checks, and show that merely having children does not opt the caller in. The new mode checks the Docket shape probed on an isolated repo. It preserves independently existing holds rather than releasing anything except the merged PR hold. The cheapest recheck is the focused CLI regression above. No real tracked epic, PR or terminal was retired to test the change.

No remaining implementation work. Publication and gate-terminal removal are left to the coordinator.
