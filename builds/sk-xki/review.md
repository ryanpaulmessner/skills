# Review: sk-xki at bb9922e

## Standards
- Small, plain-function change in `loop_record.py`. Docs consolidate the stage-log commands in `SKILL.md` → Factory; `go-queue.md` and `recovery.md` link there. No Critical or Important findings.

## Spec
- `--event hold` and `--event recovery` are refused, naming the positional command. Typed hold and recovery rows carry cause, state, outcome and resume_at. Old legacy rows still parse. `grep -- --event skills/dispatch/*.md` finds nothing.
- No script calls the legacy form. A search of `~/.claude/hooks`, docket, foreman and dotfiles found no `--event hold|recovery` caller.

## Risk
- An agent following an old copy of the docs gets a refusal that names the right command, instead of an untyped row. The hook's deliberate-stop check (`role_commands.deliberate_stop`) reads recovery rows by `evidence`, which the typed form still writes.

Result: pass.
