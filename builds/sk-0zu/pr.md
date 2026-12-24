## Summary

A design round now saves its pack at `builds/<ticket>/evidence/design-pack.md`. Before, the brief said only "under `builds/<ticket>/`", so builds wrote `builds/<ticket>/design-pack.md`, which docket rejects as not a document layout path. Publish then failed with no hint how to fix it.

```diff
 brief-template.md   Design round: mockups only
-  design-pack views under {repo}/builds/{ticket}/
+  design-pack views at {repo}/builds/{ticket}/evidence/design-pack.md (extra views under evidence/)
 design-pack/SKILL.md  mockup round: same path
 closeout.py check_copied_documents
+  stray builds/<ticket>/design-pack.md → refusal adds "(move it under builds/<ticket>/evidence/)"
```

Tickets: sk-0zu

## Try it

Nothing to try by hand until the next design round. The brief for a design-round build now names `…/builds/<ticket>/evidence/design-pack.md`, and `closeout.py publish` with a stray pack prints the move hint.

## Evidence

- **Before:** live writing-for-agents Pi sessions on `anthropic/claude-sonnet-5-5`: 0/5 put the pack under `evidence/`, and all five were unsure of the file name.
  **After:** 5/5 chose `builds/<ticket>/evidence/design-pack.md`, with extra views under `evidence/`.
- New tests:
  - `test_publish_accepts_design_pack_under_evidence`: publish succeeds and leaves `evidence/` out of the PR branch.
  - `test_publish_refuses_stray_design_pack_with_evidence_hint`: failed before the change, passes after, and the rollback leaves a clean tree.
  - `test_design_round_brief_names_evidence_path`: failed before the change, passes after.
- Gates: `python3 scripts/check.py`, and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

Skill text plus one extra clause on an existing refusal message.

**Blast Radius:** small

Design-round builds in every repo now write the pack one folder deeper. Nothing else reads the old location.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
