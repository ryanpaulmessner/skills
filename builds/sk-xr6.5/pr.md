## Summary

Each tracked repo can now carry a short factory file that names the repo and lists its local differences. Dispatch reads that file. Skills gets its own file in this PR, and drafts for docket, dotfiles and form-engine wait for their coordinators.

```text
.factory/imports/house.yaml      # OFS 0.2.0 import of rpmessner/skills:factory (coordinator, builder)
                                 #   x-house.repo + differences [{stage, note}]
scripts/check_factory.py         # check_repo_file: the house subset of import.schema.json
scripts/check.py                 # skills must carry its own file, naming rpmessner/skills
skills/dispatch/scripts/
├── repo_factory.py              # load(checkout): None if no file; refuse invalid, symlinked or foreign files
└── launch.py                    # prepare (also go, --self) loads it first; an invalid file stops before a worktree exists
docs/specs/factory.md            # decision 2: layout resolved
```

**Why `.factory/imports/house.yaml`:** OFS puts imports at `imports/<alias>.yaml` under a factory root. With that path, a repo can later grow a full factory that extends the shared one without moving the file.

**Behaviour:**
- The file pins no ref, so dispatch follows the skills checkout it runs from.
- A repo without the file works as it does today.
- Remotes are matched by repo name, so work_mac's forked skills checkout passes.

Skills' own differences, all at the build stage:
- the Python 3.9 gates
- the stage-log model check for factory changes
- the house-guard test for `pi/house-guard/` changes

Tickets: sk-xr6.5

## Try it

```bash
python3 skills/dispatch/scripts/repo_factory.py --require
```

You should see `rpmessner/skills` and its three build-stage differences.

## Evidence

- `test_repo_factory.py` has 15 tests:
  - the cases that load: no file, a valid file, a mapping source, and a fork that passes by name
  - each refusal: unknown key, missing, foreign or malformed source, wrong path, pinned ref, unknown worker, bad `x-house`, unknown stage, invalid YAML, symlink, and a repo that's not a remote
- `test_launch.py::test_prepare_reads_the_repo_factory_file`: an invalid file makes prepare exit 2, with no worktree and no loop record.
- `test_check.py`: a missing file, an invalid file and a foreign file each fail the gate.
- Negative controls: turning off the stage check, the remote check or the `load` call each made tests fail.
- The vendored OFS schemas, through jsonschema, accept skills' file and all three drafts, and reject a broken sample.
- Gates, all passing:
  - `verify-factory-stage-log` reports only the known findings
  - `verify-merge-approval` finds no rule breaks
  - `scripts/check.py`: 0 errors
  - dispatch and `scripts` suites: OK under the current Python and 3.9

Drafts are in `builds/sk-xr6.5/evidence/` (`docket-`, `dotfiles-` and `form-engine-factory.yaml`, plus `notes.md`). Each goes to its repo's coordinator after this merges.

## Merge Danger

**Door:** two-way

**Blast Radius:** launches

`prepare` now refuses a launch when a repo's factory file is invalid. Only skills has a file, and it passes. The file format is new, and nothing else reads it yet.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
