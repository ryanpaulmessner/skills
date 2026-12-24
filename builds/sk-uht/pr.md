## Summary

Each factory gate now names the docket approval it consumes, and the factory check refuses a factory where an approval kind isn't covered by exactly one gate. The real build's return from a design round records which gate approved it.

```diff
 factory/factory.yaml
   select.gates.go               + x-approval: go
   design.gates.design-question  + x-approval: design
   merge-approval.gates.approve  + x-approval: pull-approve
 scripts/check_factory.py
+  _check_approval_kinds: each gate has one known kind; each kind maps to exactly one gate (nested stages included)
 loop_record.py record_stage
+  design → build (allowed edge) adds "gate": "design-question"
```

Tickets: sk-uht

## Evidence

- The factory check passes on the real factory. It fails naming the gate or kind for each of these:
  - a missing design gate
  - two Go gates
  - an unknown kind
  - a duplicate in a nested stage
- `real_build_after_a_design_round` failed with `None != 'design-question'` before the writer change, and passes after it.
- The installed docket reads a stage entry carrying `gate`, and keeps the extra key.
- Gates at a640491: `scripts/check.py`, `unittest -s scripts`, and the dispatch suite on both Pythons all pass.

Questions and steps carry no gate, because docket has no field for one. No Try it: data and checks only.

## Merge Danger

**Door:** two-way

**Blast Radius:** factory check

Every commit runs the factory check. The new stage-log key is additive.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
