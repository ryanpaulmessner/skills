# Build Report: sk-xr6.1

## Summary of changes

- **Shared factory folder:** `factory/` at the repository root (chosen per spec "Left to the builder"). Nothing in `skills/dispatch/*`, `launch.py`, or `docket` reads it yet.
- **OFS 0.2.0 schema source & pin:**
  - Source repository: `https://github.com/warpdotdev/open-factory-spec`
  - Spec version: `0.2.0`
  - Pinned commit: `131a6e04ef01c287967a0470a55a9cf48b05b907`
  - Vendored read-only byte-identical copies in `factory/schemas/`: `factory.schema.json`, `worker.schema.json`, `common.schema.json`, `import.schema.json`, with provenance in `factory/schemas/PROVENANCE.md` and the upstream MIT license added to `THIRD_PARTY_NOTICES.md`.
- **Shared factory & workers:**
  - `factory/factory.yaml`: OFS 0.2.0 root manifest (`schemaVersion: "0.2.0"`, `name: house`, `codeForges: [github]`, `repositories: [{owner: rpmessner, name: skills}]`, `workerDefaults: {}`) with the 11-stage blueprint matching `docs/specs/factory.design.md` (`select`, `prepare`, `design`, `build`, `review`, `correct`, `try-it`, `publish`, `merge-approval`, `integrate`, `close-out`), human gates (`go`, `design-question`, `approve`), and `x-house` rules (fallback order Neon → Carbon → pi Astra → pi Opus, complex-slice Opus rule, 3-round stuck-review Fable rule, `--model` override, non-stage events, abandon-to-end rule, and gate mappings).
  - `factory/workers/coordinator/worker.md`: `workerRole: foreman`, `harness.type: claude-code`.
  - `factory/workers/builder/worker.md`: `workerRole: implement`, `harness.type: agy`, `harness.model: gemini-4-neon-high`.
- **House check & skills gate:**
  - `scripts/check_factory.py`: stdlib-only Python 3.9 CLI and module (`check_factory(factory_dir)`) doing YAML/frontmatter subset parsing (with duplicate key rejection), required keys, `x-` prefix enforcement on unknown keys, worker & foreman validation, and blueprint stage-graph reachability (from `start` and to `end`).
  - `scripts/test_check_factory.py`: 12 unit tests generating failing fixtures in `tempfile.TemporaryDirectory()` (unreachable stage, missing worker, unknown key without `x-` in manifest/stage/worker, `x-` keys accepted, stage unable to reach `end`, missing foreman, duplicate YAML key, missing required key, default CLI arg, and PyYAML parser cross-check when `yaml` is available).
  - `scripts/check.py` & `scripts/test_check.py`: wired one `check_factory.check_factory(os.path.join(ROOT, "factory"))` call into the skills gate and added `test_failing_factory_fails_gate`.
- **Standard Draft 2020-12 schema check:**
  - `scripts/check_factory_schema.py`: standalone Python 3.9-compatible script validating `factory.yaml` and every `workers/*/worker.md` frontmatter against the pinned vendored OFS 0.2.0 JSON Schemas using `jsonschema.Draft202012Validator`, `referencing.Registry`, and `PyYAML` (with a `UniqueKeyLoader` rejecting duplicate mapping keys).
- **Repo doc allowlist:**
  - `docket.toml`: added `"factory/**/*.md"` to `[docs].allow` (approved by coordinator `t2j7`) so `docket check` accepts `factory/workers/*/worker.md` and `factory/schemas/PROVENANCE.md`.

## Evidence

### TDD RED → GREEN trail
1. **Real factory passes (`test_real_factory_passes`)**:
   - RED: `python3 -m unittest scripts.test_check_factory.CheckFactoryCliTest.test_real_factory_passes` → `FAIL: AssertionError: 1 != 0` against stub `scripts/check_factory.py`.
   - GREEN: implemented stdlib YAML/frontmatter loader and CLI → `Ran 1 test in 0.014s OK`.
2. **Unreachable stage fixture fails (`test_unreachable_stage_fails`)**:
   - RED: `AssertionError: 0 != 1 : factory: 3 stages, 2 workers, 0 errors`.
   - GREEN: implemented blueprint graph reachability walk (from `start` and reverse reachability to `end`) → `Ran 2 tests in 0.052s OK`.
3. **Missing worker fixture fails (`test_missing_worker_fails`)**:
   - RED: `AssertionError: 0 != 1 : factory: 2 stages, 2 workers, 0 errors`.
   - GREEN: implemented worker existence, single-foreman, `spawnableBy`, and prompt-file checks → `Ran 3 tests in 0.064s OK`.
4. **Unknown key without `x-` prefix fails (`test_unknown_key_without_x_prefix_fails`, `test_unknown_key_in_stage_and_worker_fails`)**:
   - RED: both tests failed with `AssertionError: 0 != 1 : factory: 2 stages, 2 workers, 0 errors`.
   - GREEN: implemented OFS 0.2.0 allowed-key + `x-` extension checks and manifest/harness structure checks → `Ran 6 tests in 0.100s OK`.
5. **Skills gate fails on broken factory (`test_failing_factory_fails_gate`)**:
   - RED: `AssertionError: 0 != 1 : 2 skills, always-on ~2/0 tokens, 0 errors`.
   - GREEN: wired `check_factory.check_factory(os.path.join(ROOT, "factory"))` into `scripts/check.py` → `Ran 3 tests in 0.064s OK`, `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`.
6. **Standard Draft 2020-12 schema validator (`scripts/check_factory_schema.py`)**:
   - Real factory: `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py` → `schema: factory.yaml + 2 workers validated against OFS 0.2.0, 0 errors` (exit 0; also verified on Python 3.9 with `--python 3.9`).
   - Planted violation probes in temp dirs: rejected non-`x-` top-level key (`'bogusTopKey' does not match any of the regexes: '^x-'`), non-`x-` worker key (`'bogusWorkerKey' does not match any of the regexes: '^x-'`), invalid `workerRole` (`'wizard'`), and duplicate YAML mapping key (`while constructing a mapping`).
   - Cross-checked `check_factory.parse_yaml_mapping` and `parse_frontmatter` against `yaml.safe_load` on `factory/factory.yaml` and both `worker.md` files: exact equality.

### Child terminals
None started.

## Code review findings (diff against `17f5e3aca143daceed05d448424c384cde80fe4f`)

### Standards
- **Important (fixed in `89b1b0a`):** `scripts/check_factory_schema.py:122,147` sorted `iter_errors(...)` by `list(e.absolute_path)`, which can raise `TypeError` in Python 3 if two schema errors compare `int` list indices against `str` keys at the same depth. Changed to `key=lambda e: ([str(p) for p in e.absolute_path], e.message)`.
- **Minor (fixed in `89b1b0a`):** `scripts/check_factory.py:175` assumed `item_indent = cur_indent + 2` for block sequence mappings instead of computing the actual column offset after `-`. Changed to `cur_indent + len(content) - len(rest)`.
- **Open:** None.
- **Declined to judge:** `factory/schemas/*.json` (byte-identical vendored copies from upstream).
- **Verdict:** Ready (after `89b1b0a`).

### Spec
- Checked every requirement in `sk-xr6.1`, `docs/specs/factory.md`, `docs/specs/factory.design.md`, and `builds/sk-xr6.1/brief.md` + coordinator answers: 11 stages and all transitions match the Proposed stage graph, 3 reused gates, coordinator (`workerRole: foreman`, `claude-code`) and builder (`workerRole: implement`, `agy` / `gemini-4-neon-high`), `x-house` rules, stdlib Python 3.9 house check wired into `scripts/check.py`, separate Draft 2020-12 schema check script, vendored schemas with provenance, and off-limits paths untouched.
- **Open:** None.
- **Declined to judge:** Per-repo factory files and runtime readers in `dispatch`/`launch.py`/`loop_record.py` (later tickets).
- **Verdict:** Ready.

### Risk (Blast radius)
- **What it does:** Adds `factory/` and validation scripts, adds one `check_factory` call to `scripts/check.py`, adds `"factory/**/*.md"` to `docket.toml`, and appends the OFS MIT notice to `THIRD_PARTY_NOTICES.md`.
- **Safety fact (Proof level 4):** `scripts/check.py` still runs cleanly in isolated mode (`python3 -I` and `uv run --python 3.9 --no-project python -I`), `scripts/sync.py` imports `check` cleanly without side effects, `test_check.py` symlinked-script behavior holds, and `docket check` passes on all newly added markdown files. Proven by running `python3 -I scripts/check.py` (0 errors), `uv run --python 3.9 --no-project python -I scripts/check.py` (0 errors), `python3 -I -c "import sys; sys.path.insert(0, 'scripts'); import sync; print('sync import ok')"` (`sync import ok`), and `docket check` via commit hooks (`tickets valid`).
- **Confirmed risks:** None remaining after `89b1b0a`.
- **Cleared risks:** `skills/dispatch/*` untouched (585 tests pass); `scripts/test_python39.py` AST check passes across all scripts including both new scripts.
- **Verdict:** Ready.

## Remaining work

None.

## Commits

Branch: `feat/sk-xr6.1-ofs-factory` (base `17f5e3aca143daceed05d448424c384cde80fe4f`)

- `ca46e39` — `chore(sk-xr6.1): vendor OFS 0.2.0 schemas with provenance and allow factory docs`
- `402ef77` — `feat(sk-xr6.1): add shared OFS 0.2.0 factory and worker definitions`
- `091dd94` — `feat(sk-xr6.1): add factory checks, schema validator, and wire skills gate`
- `89b1b0a` — `fix(sk-xr6.1): harden schema error sorting and sequence item indentation`

Final HEAD: `89b1b0a12d03e3429a006580602d6632faccf0fc`

## Final gates

Recorded via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.1 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s scripts' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s scripts' \
  --gate 'uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py')
```

Exact ordered gate list (all exit 0 at HEAD `89b1b0a12d03e3429a006580602d6632faccf0fc`, receipt in `builds/sk-xr6.1/gates.json`):
1. `python3 scripts/check.py` — exit 0 (`68 skills, always-on ~2469/2500 tokens, 0 errors`)
2. `nice -n 19 python3 -m unittest discover -s scripts` — exit 0 (`Ran 20 tests ... OK`)
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — exit 0 (`Ran 585 tests ... OK`)
4. `uv run --python 3.9 --no-project python -m unittest discover -s scripts` — exit 0 (`Ran 20 tests ... OK`)
5. `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py` — exit 0 (`schema: factory.yaml + 2 workers validated against OFS 0.2.0, 0 errors`)

Recorder output:
```text
check_gate sk-xr6.1: ok
gates feat/sk-xr6.1-ofs-factory: ok
```
