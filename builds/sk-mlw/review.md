# Review: sk-mlw at f50ed54

## Standards
- One small helper, `restart_resume_at`, plus one changed call. Tests reuse `failed_start` with two small helpers.

## Spec
- Restart resumes at `correct` from a fix round, at `build` from a build, and at `design` for a design round. `resume` and `fallback` already wrote the logged stage, and the new tests pin that.
- `factory.yaml` needs no change: the recovery edge (`held → return_to`, `return_to_only`) already allows `correct`. `docs/specs/factory-runner.md` requires `resume_at` to equal the held row's `return_to`, which this now does.

## Risk
- **Behaviour change checked:** the step-up restart (`recovery_grant`) now goes through the same mapping instead of the default. `stopped_step_up_grant` only returns a grant for a `step_up` job, which exists only for a fix round, so the stage is `correct` and the result is unchanged.
- The stage-log check and mutants pass; this changes a `factory_event` call.

Result: pass.
