# sk-xr6.36 — Recovery returns to the interrupted state

## What changed

`factory/factory.yaml` row 37 now resumes only at `return_to`. The normal rows read the records next and decide whether to advance. `docs/specs/factory-runner.md` records the rule in row 37, decision 22 (owner answer `fm-q-b0f991ac71a0aa4f`, replacing `fm-q-cc56e9defa91ec90`), and acceptance check 18. `scripts/check_factory.py` rejects any other destination for `recovery_resume`; its CLI regression test covers the old dynamic target, a concrete forward state, and `held`.

### Exact row 37 change for Foreman

Before:

```yaml
      guard: return_to_or_edge # target is return_to or on an edge from its stage.
      to: target
```

After:

```yaml
      guard: return_to_only # resume_at must match the interrupted state; normal rows use the records at the next read.
      to: return_to
```

`return_to_only` requires the existing `resume_at` payload to equal the saved interrupted state; it does not add or remove a result field. `from: held`, `event: recovery_resume`, `source: agent`, and effects `docket_release` and `log_recovery` are unchanged. Foreman's pin bump needs to account for both renamed symbols. Foreman was not edited.

## Evidence

- RED: `nice -n 19 python3 -m unittest discover -s scripts -p test_check_factory.py -k test_recovery_resume_requires_return_to` exited 1 against the old checker. It accepted `target` and `held` (`0 errors`); it rejected `building` but without the recovery-specific diagnostic.
- GREEN: `nice -n 19 python3 -m unittest discover -s scripts -p test_check_factory.py` passed all 36 tests, including the real factory and the three rejection cases.
- Parsed the committed base factory and the new factory using `parse_yaml_mapping`. Updating only row 37's guard and destination made the parsed documents equal. No other runner row or blueprint edge changed.
- Stage log pre-commit run: NoFaults checked 608 distinct states, OneFault checked 2,666; no rule broke. The mutant verifier caught all 14 mutations. This model covers dispatch stage logging, not Foreman's recovery runtime.
- Offline `docket check` in the skills main checkout: `valid: true`, no errors, four pre-existing uncommitted-ticket warnings.

## Review notes

- **Standards — Ready:** No findings. The transition remains in the declared machine; the validation and test use the existing CLI seam and stdlib. The row comment documents what happens on the next records read, which the row alone cannot express.
- **Spec — Ready:** No findings. Row 37, decision 22, and acceptance check 18 agree. Parsed comparison confirms no change to the rest of the factory. Foreman and browser work are outside the brief.
- **Risk — Ready for skills:** The parsed comparison and CLI test prove the shared blueprint's edges still validate (level 4). The named guard and destination are a deliberate cross-repo contract change; Foreman's model still names `return_to_or_edge`. Notify Foreman before its pin bump and rerun its generated model there. The stage-log checker does not verify that integration. Its skill's documented sync commit predates existing dispatch changes; no stage-log model or sync marker was changed in this slice.

## Commit and final gate

Passing HEAD: `057fefbab95969b8a9eb4d05fac2a9c774820f86`. Worktree clean. Started the final gate in labelled Herdr terminal `t4v7`; `hc wait t4v7` returned exit 0. No child agents or test sessions were started.

```sh
hc run --bg --label ticket=sk-xr6.36 --label scratch=1 --cwd ~/dev/utils/skills --name xr6-36-row37-gate env JAVA_TOOL_OPTIONS=-XX:ActiveProcessorCount=4 nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.36 --gate 'python3 scripts/check.py' --gate 'python3 -m unittest discover -s scripts' --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py'
```

`builds/sk-xr6.36/gates.json` records exit 0 for all four commands in that order, pinned to the passing HEAD. Terminal output:

```text
check_gate sk-xr6.36: ok
gates fix/sk-xr6.36-row37-return-to: ok
```

No remaining work in this build. Foreman's later pin bump and model verification remain outside this ticket.
