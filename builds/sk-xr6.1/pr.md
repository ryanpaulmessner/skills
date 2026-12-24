## Summary

Skills gets its shared factory as an Open Factory Spec 0.2.0 folder. The skills gate checks it. Nothing reads it yet: dispatch follows it from sk-xr6.4.

```text
factory/
├── factory.yaml          # 11 stages: select → prepare → design → build → review ⇄ correct
│                         #   → try-it → publish → merge-approval → integrate → close-out
│                         # gates: go, design-question, approve; x-house model rules
├── workers/
│   ├── coordinator/worker.md   # workerRole: foreman, harness claude-code
│   └── builder/worker.md       # workerRole: implement, harness pi, anthropic/claude-sonnet-5-5
└── schemas/              # OFS 0.2.0 JSON Schemas, byte-identical, pinned (PROVENANCE.md)
scripts/
├── check_factory.py          # plain Python 3.9: required keys, x- prefix, workers, stage graph
├── check_factory_schema.py   # jsonschema Draft 2020-12 against the pinned schemas
└── check.py                  # + one call to check_factory
```

Also changed:
- `docket.toml` allows `factory/**/*.md` as documents.
- `THIRD_PARTY_NOTICES.md` carries the OFS MIT licence.

The schemas come from `warpdotdev/open-factory-spec` at commit `131a6e04ef01c287967a0470a55a9cf48b05b907`.

The builder model and fallback order match this desktop today:
- **Builder:** Pi with `anthropic/claude-sonnet-5-5`, Ryan's switch on 2026-12-18.
- **Fallback:** Sonnet, then `openai-codex/gpt-6.3-astra`, then `anthropic/claude-opus-5-5`.
- **Unchanged:** the rule that complex slices use Opus, and the rule that switches to Fable after three stuck review rounds.

Tickets: sk-xr6.1

## Evidence

Nothing to try by hand: no tool reads the factory yet.

- **Before:** no factory, and nothing checks one.
  **After:**
  - `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`, with the factory check included.
  - `scripts/test_check_factory.py` (12 tests): each failure fixture is generated in a temporary folder and fails. The fixtures cover an unreachable stage, a stage that can't reach `end`, a missing worker, a missing foreman, an unknown key without `x-`, a duplicate key, and a missing required key.
  - `test_failing_factory_fails_gate`: a broken factory fails `check.py`.
  - `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py` → `schema: factory.yaml + 2 workers validated against OFS 0.2.0, 0 errors`.
  - Planted violations are rejected: a non-`x-` key, an invalid `workerRole`, a duplicate key.
  - The plain-Python parser gives exactly what `yaml.safe_load` gives on all three real files.
- Gates:
  - `python3 scripts/check.py`
  - `scripts` unittests
  - `skills/dispatch/scripts` unittests
  - the Python 3.9 `scripts` unittests
  - the schema check above.

  All pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

`check.py` now fails when the factory is broken, so a later edit to `factory/` has to keep it valid. Everything else is new files.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
