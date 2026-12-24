## Summary

This is SkillOpt Phase 0a, part 3: the source audit at the pinned commit, recorded in `research/skillopt.md`. SkillOpt is installed from source outside the repo.

```diff
 research/skillopt.md
+## Source audit at the pin (sk-i4k.5, 2026-12-19)
+  gate strict >, ties reject            gate.py:205, reject :223
+  slow and meta updates off by config   use_slow_update, use_meta_skill (base defaults: on)
+  1 epoch, 1 batch of 4, 1 worker, 1 patch, gate on, gate metric soft  -> config keys named
+  caveats: failure_only, worker count and edit budget are read from the adapter, not YAML
```

Tickets: sk-i4k.5

## Evidence

Every assumption in the spec holds at `1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc`, with file and line cited. The full record is in `builds/sk-i4k.5/run-record/audit.json`, which is kept out of the repo.

**Install:** `~/.local/share/skillopt/venv` (Python 3.12, uv), built from the pinned clone.
- `import skillopt` loads the installed copy, and its version is 0.2.0.
- The installed tree matches the pinned source, apart from two YAML data files the wheel doesn't package and the house setup doesn't use.

**Caveats the runner must honour:** the spec's training shape fails silently with a naive config.
- `gradient.failure_only` in YAML is inert, because reflection reads the adapter attribute.
- The worker count and the edit budget each exist in both places, so both must be set.
- The base defaults are large: 4 epochs, batch 40, 16 workers, learning rate 4, slow and meta updates on. Every one must be overridden.

`scripts/check.py`: 0 errors. The dispatch suite passes under the current Python and 3.9.

Nothing to try: nothing was run, and no model was called.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

It adds 24 lines to a research note.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
