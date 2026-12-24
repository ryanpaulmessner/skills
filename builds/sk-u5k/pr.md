## Summary

Copies of the foreman fork's factory spec, its design pack and its Herdr comparison, as inputs for the phase-2 runner spec (sk-xr6.7). They are a record, not skills specs, and each opens with a header naming its source commit.

```text
docs/specs/foreman-fork/
├── open-factory-spec.md          # the fork's Open Factory Spec compliance spec
├── open-factory-spec.design.md   # its design pack (the TLA+ model files were never committed)
└── herdr-comparison.md           # the fork's Herdr research note
```

Tickets: sk-u5k

## Evidence

The repo is public, so the text is scrubbed. Each replacement is listed in the build report:
- a private repo name
- a private claude.ai link
- scratch and home paths
- the owner's name (18 places)
- work card IDs, commit IDs and ticket IDs

The text is otherwise as written.

- `rg -n -i "brand|claude\.ai/artifact|/private/tmp|/Users/|ryanpaul" docs/specs/foreman-fork/`: no output.
- A wider search for names, account names, IDs and user paths finds nothing. Kept on purpose: public project names (foreman, Herdr, Warp's spec repo) and "the Mac".
- `python3 scripts/check.py`: 0 errors.

No Try it: documents only.

## Merge Danger

**Door:** one-way

**Blast Radius:** public docs

Once published, the text is public even if removed later. Skim it for anything private before approving.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
