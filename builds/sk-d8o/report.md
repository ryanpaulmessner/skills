# Report: sk-d8o

## Decision: (a) holds

The TLA+ model check runs directly as an agent script with no owner intervention:
- Toolchain present on host: `node v26.13.1`, `mise 2026.12.10` with `java@temurin-25` and `tla2tools@1.7.4` already cached (`skills/statechart/scripts/run.ts` resolves both via `mise where` / `mise which`).
- `skills/statechart/SKILL.md` keeps `disable-model-invocation: true` so standalone `/statechart` stays user-invoked (matching `skills/flow/SKILL.md` and preserving the always-on token budget at `2469/2500`; dropping `disable-model-invocation` with the current description would add ~72 tokens and exceed the 2500 budget).
- `design-pack` now explicitly runs `../statechart/scripts/statechart` directly for each proposed/changed machine and embeds `chart.mmd`, rules checked, broken-rule paths, scratch path, and rerun command for the owner to review—with no owner `/statechart` step.

## What changed

- `skills/design-pack/SKILL.md`:
  - `## State` template slot: specifies `"Proposed"` is checked directly by running `../statechart/scripts/statechart` against the spec's rules (no owner `/statechart` step) and includes the scratch path and rerun command.
  - `## Steps` (step 2): instructs the agent to run `../statechart/scripts/statechart` directly using `../statechart/SKILL.md`, explicitly forbids asking the owner to run `/statechart` or filing an owner step for the model check, and aligns the missing-toolchain rule.
- `skills/statechart/SKILL.md`:
  - Provenance comment updated to record the adapted edits.
  - `## In the house planning flow`: clarifies `/statechart` is user-invoked (`disable-model-invocation: true`) only for standalone use, while `design-pack` runs `scripts/statechart` directly as an agent step and never files an owner step.
  - `## Run` (House toolchain): clarifies that when `mise` is already installed (or `TLA2TOOLS` + `JAVA` 11+ are set), `scripts/statechart` runs without asking the user; resolves the previous contradiction with `design-pack` by stating to stop and ask the user to install the toolchain rather than drawing by hand if neither works.

## Evidence

### 1. Live model checks run by the agent (no owner step)

Ran `~/dev/utils/statechart-check/skills/statechart/scripts/statechart` against two proposed machines (`OrderLifecycle` and `PayoutBatch`) in a scratch dir (`/tmp/sk-d8o-verify`, cleaned up after):
- `OrderLifecycle`: exit 0 — `TLC reached 5 states and 7 steps. The chart draws 5 states and 5 arrows. Rules that hold: NeverPaidAfterCancel, NoDeadlock`.
- `PayoutBatch`: exit 0 — `TLC reached 5 states and 7 steps. The chart draws 5 states and 4 arrows. Rules that hold: SettleRequiresLock, NoDeadlock`.

### 2. Live Pi sessions (`writing-for-agents`, two-machine design pack scenario)

All test sessions ran read-only interactive Pi (`pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `ticket=sk-d8o` and `scratch=1`, and were stopped with `hc kill`.

- **Before (initial baseline, `t2t6`, `t2t7`, `t2t8`, `t2t9`, `t2tb`)**: 5/5 said 0 owner steps, but every session had to write a reconciliation paragraph resolving the conflict between `flow/SKILL.md` (`statechart*`), `statechart/SKILL.md` (`disable-model-invocation: true`), and `design-pack/SKILL.md` ("follow `../statechart/SKILL.md`").
- **Before (docket-chat harness framing, `t2tg`, `t2th`, `t2tj`, `t2tk`, `t2tm`)**: 5/5 again resolved to 0 owner steps after reading `statechart/SKILL.md`, still spending extra reasoning reconciling the `statechart*` / `disable-model-invocation: true` conflict (1m6s wall time, 15k–17k input tokens). (In live `docket-chat` on `sk-xr6`, the ambiguity caused step `sk-s-e0e662015cca9b4d` to be filed.)
- **After (`t2tn`, `t2tp`, `t2tq`, `t2tr`, `t2ts`)**: 5/5 converged immediately on 0 owner steps, citing the explicit rule in both `design-pack/SKILL.md` and `statechart/SKILL.md` that `/statechart` is user-invoked only for standalone use and `design-pack` runs `scripts/statechart` directly on both `OrderLifecycle` and `PayoutBatch` (45s wall time, 7.5k–14k input tokens).

Stopped test session addresses: `t2t6`, `t2t7`, `t2t8`, `t2t9`, `t2tb`, `t2tg`, `t2th`, `t2tj`, `t2tk`, `t2tm`, `t2tn`, `t2tp`, `t2tq`, `t2tr`, `t2ts`.

## Code review (against `630605149038523739633e86d342b0a48ac7ba73`)

- **Standards**: 0 Critical, 0 Important, 0 Minor. Provenance comment updated, `catalog.toml` consistent, always-on budget unchanged (`2469/2500`), contradiction between `design-pack` and `statechart` on missing toolchain resolved.
- **Spec (`sk-d8o`)**: 0 Critical, 0 Important, 0 Minor. Option (a) implemented and empirically proven; out-of-scope skills untouched.
- **Risk**: 0 Critical, 0 Important, 0 Minor. Docs-only change; `scripts/check.py` passes with 0 errors and `scripts/statechart` verified live.

## Discovered work (out of scope)

- `skills/flow/SKILL.md` line 16 still says `proposed state machines and stateful app flows checked with statechart*`. Since `flow` is out of scope here, leaving it untouched; a small follow-up could clarify `(checked via design-pack's statechart script)` while keeping `statechart*` in `By situation` for standalone use.

## Remaining work

None.

## Commits

- `7609cd624e5c1994c6761fffc511157882243b99` (`7609cd6`) — `fix(sk-d8o): run statechart script directly in design-pack`

## Final gates

Passing HEAD: `7609cd624e5c1994c6761fffc511157882243b99`

Recorded via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-d8o \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Output:
```text
check_gate sk-d8o: ok
gates fix/sk-d8o-statechart-check: ok
```
(`python3 scripts/check.py` also verified directly: `68 skills, always-on ~2469/2500 tokens, 0 errors`.)

## Verification summary (`verify-before-claiming`)

- **Changed**: `skills/design-pack/SKILL.md`, `skills/statechart/SKILL.md` (commit `7609cd624e5c1994c6761fffc511157882243b99`).
- **Verified**: live two-machine `scripts/statechart` execution (exit 0 on both), 15 live Pi sessions (10 before, 5 after, 5/5 after-edit convergence on 0 owner steps), `scripts/check.py` (0 errors, 2469/2500 tokens), and all three final gates recorded via `closeout.py gate sk-d8o` (exit 0).
- **Not verified**: live Claude Code `docket-chat` session (tested with authorized read-only `google-ai-ultra/gemini-4-neon` Pi sessions instead).
