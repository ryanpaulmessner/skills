# Report: sk-xr6.5

Status: complete. Branch `feat/sk-xr6.5-repo-factory`, passing HEAD `6f35f1141fe04f637e60ae81e722070f3af51b64` (main merged, including sk-xr6.8 and sk-xr6.11).

## What changed

- **Layout (spec decision 2's resolution, `docs/specs/factory.md`).** Each repo's file lives at `.factory/imports/house.yaml` in its main checkout. It is an OFS 0.2.0 import file with `source: rpmessner/skills`, `path: factory`, no `ref` (dispatch follows the skills checkout it runs from), and `workers: {include: [coordinator, builder]}`. House keys go under `x-house`: `repo` (`owner`, `name`) and `differences`, a list of `{stage, note}`, where `stage` must be a shared blueprint stage. Why this layout: OFS puts imports at `imports/<alias>.yaml` under a factory root, so `.factory/` can later hold a full repo factory that extends the shared one without moving the file. I rejected two alternatives. A root `factory.repo.yaml` has no OFS meaning. Putting the file inside skills' `factory/` would mix skills' own file into the shared tree. The "Left to the builder" item now points at the resolution.
- **Check (`scripts/check_factory.py`).** `check_repo_file(path, factory_dir)` checks the house subset of `import.schema.json`:
  - unknown non-`x-` keys
  - source shorthand or mapping form; it must be rpmessner/skills, with no ref
  - `path: factory`
  - only a `workers` selector, naming workers that exist
  - `x-house.repo`, and each difference's stage and note
- **Gate (`scripts/check.py`).** Skills must have its own file, and the file must name rpmessner/skills.
- **Skills' own file: `.factory/imports/house.yaml`.** It lists three build-stage differences: the Python 3.9 gates, the stage-log model check, and the house-guard test.
- **Loader (`skills/dispatch/scripts/repo_factory.py`).**
  - `load(checkout)` returns None when the file is missing, which keeps today's behaviour.
  - It raises a `ValueError` naming the file and every error when the file is invalid, a symlink, or names a repo that none of the checkout's GitHub remotes has. Remotes are matched by repo name, so forks pass: the work_mac skills checkout has a fork as origin.
  - CLI `repo_factory.py [--require] [CHECKOUT_OR_FILE]` prints the repo and its differences by stage. `--require` makes a missing file a failure; a file path validates that file alone.
- **`launch.py`.** `prepare` (also used by `go` and `--self`) calls `repo_factory.load(repo)` first, so an invalid file stops the launch before any worktree or loop record exists.
- **Docs.** The dispatch `SKILL.md` Factory section gains one paragraph: at startup run `repo_factory.py` in the main checkout and apply each note at its stage. The coordinator `worker.md` body gains one sentence.
- **Drafts** in `builds/sk-xr6.5/evidence/`: `docket-factory.yaml`, `dotfiles-factory.yaml`, `form-engine-factory.yaml`, plus `notes.md` with one paragraph per repo for its coordinator. form-engine is on this machine (`~/dev/music/form-engine`), so its differences are filled in rather than marked unknown.

## Evidence

- `test_repo_factory.py` has 15 tests: missing file → None; valid file → repo and ordered differences; mapping source with `differences: []`; refusals for an unknown key, missing, foreign or malformed source, wrong path, pinned ref, an unknown worker, a non-worker selector, a missing or bad `x-house`, an unknown stage, invalid YAML, a symlink, and a repo name not among the remotes; forks pass by name; CLI output and exit codes; skills' own file passes.
- `test_launch.py::test_prepare_reads_the_repo_factory_file`: an invalid file makes prepare exit 2 with the message, with no worktree and no loop record. A valid file prepares normally.
- `test_check.py` has three new tests: a missing file, an invalid file, and a file naming another repo each fail the gate.
- Negative controls: I disabled the stage check (2 tests failed), the remote-name check (1 failed) and the `load` call in `prepare` (1 failed), then restored each.
- I ran the official OFS validator (jsonschema Draft 2020-12 with the vendored `import.schema.json` and `common.schema.json`, via `uv run --with jsonschema --with pyyaml`). It accepted skills' file and all three drafts, and rejected a broken sample with an unknown key and a bad source. The house YAML parser's output equals PyYAML's for all four files.
- `repo_factory.py <draft>` passes for each draft. `repo_factory.py --require` in this worktree passes.
- I ran `docket check` in the main checkout: valid, no errors.

## Review (diff against 6ca64ed, my commits only)

- **Standards.** No findings. Stdlib only, compatible with Python 3.9, the existing `check_factory` parser style, and GIT_* variables stripped in the git subprocess. Minor: `check_repo_file` reads `factory.yaml` again rather than sharing `inspect_factory`'s parse. I kept it separate on purpose, so the two jobs are not merged into one function.
- **Spec.**
  - Every Done-when item is met.
  - A repo with no file keeps today's behaviour.
  - No edits to other repos, `factory/schemas/`, FACTORY_STEPS, graph edges, `pi/house-guard/` or the skillopt specs.
  - Minor, unrequested: one sentence in the coordinator `worker.md` body. `factory/` is in scope, and the sentence is how coordinators learn about the file.
- **Risk.**
  - Important, fixed in `5cb04c8`: the first version compared the origin's owner/name, which would have refused every launch on work_mac's forked skills checkout. It now matches the repo name against any GitHub remote.
  - The file is a new public format. Nothing else reads it, and docket does not parse it.
  - `launch.py`, and through `runpy` also `closeout.py`, now imports `check_factory` at load time. `model_fallback` already loads it there.
  - `check.py` now requires skills' file. It is tracked, so every skills checkout has it after merge.
- **Open, for the coordinator:**
  - Should `factory.yaml` `repositories` list each adopted repo? Nothing reads it today, and I left it unchanged.
  - docket's AGENTS.md says "no `stage` key" in ticket files, while the factory sets `stage`. docket's coordinator also uses `docs/coordinator.md` rather than `launch.py`. Both need settling before docket switches; see `evidence/notes.md`.
  - form-engine's AGENTS.md still points at the retired `foreman` skill.

## Gates

Recorded at `6f35f11` with:

```
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.5 --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Output: `check_gate sk-xr6.5: ok`, `gates feat/sk-xr6.5-repo-factory: ok`.

Earlier attempts:
- `gate-fail-1.log`: before main had sk-xr6.8, `verify-factory-stage-log/check.py` exited 1 on the known baseline.
- `gate-fail-2.log`: two `test_launch` 10-second subprocess timeouts under load average about 14. The same suite passed directly just before (693 tests on 3.9) and passed again in the final run.

Also run:
- `verify-factory-stage-log/check.py` ends with `check: only the known findings` (exit 0 after sk-xr6.8).
- `verify-merge-approval/check.py`: `check: no rule breaks`. My change does not touch `closeout.py`; I ran it anyway after merging main.
- `python3 -m unittest discover -s scripts`: OK, both on the current Python and under uv with 3.9.

## Commits

`9d64454`, `e3c321e`, `d324390`, `5cb04c8`, plus the merges of main `aabf255` and `6f35f11`.

## Remaining

None for this build. The other three repos adopt their drafts through their own coordinators. I started no test sessions, so there are no terminals to stop.
