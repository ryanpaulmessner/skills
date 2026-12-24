# Report: sk-81o

**Status: Complete** — all skill-text updates, scratch-repo guard/execution probes, `writing-for-agents` live Pi baseline + post-edit sessions (`anthropic/claude-sonnet-5-5`), code review, and final gate recordings passed.

## What changed

Committed on `fix/sk-81o-owner-steps` at `ad57ba00fd67e905cd73442013670d4137f72b30`:

- `skills/dispatch/chat.md` — Updated **Write by source** to instruct owner chat to file owner-only actions (e.g. running `/tight-spec` on a spec ticket) as docket steps via `python3 ~/.agents/skills/dispatch/scripts/ask.py step <ticket> '<instruction>' --then '<next action>'` rather than leaving them as chat text only (noting bare `docket step create` stays blocked by the guard). Removed `steps` from the coordinator-only list on line 11 while keeping claims, status changes, holds, releases, launches, etc. with the coordinator and step completion with the owner.
- `skills/dispatch/SKILL.md` — Updated **Owner asks** lines (53–54 only) to use `python3 "$D/ask.py" question` and `python3 "$D/ask.py" step` directly and cover any owner-only action ("do, try or run"), never chat text only.
- `skills/tickets/SKILL.md` — Retitled `### Owner asks (docket coordinators)` to `### Owner asks (docket)`, stated that both owner chat and the coordinator file questions and steps through `ask.py` (bare `docket step create` stays blocked outside a coordinator), and replaced the `docket step create` example in the step bullet with `python3 ~/.agents/skills/dispatch/scripts/ask.py step <id> '<instruction>' --then 'Resume <id>: <next action>'`.
- `skills/to-tickets/SKILL.md` — Added hand-back rule under `## 6. Hand back`: on docket, when a published ticket's next action is owner-only (e.g. running `/tight-spec` on a spec ticket), file a step on that ticket from the main checkout via `ask.py step` so it appears in docket's Your steps, never chat text only.
- `skills/tight-spec/SKILL.md` — Added handoff rule under `## 5. Gate and hand off`: in a docket repo, if the handoff leaves any ticket waiting on an owner-only action (e.g. running `/tight-spec` on another spec ticket), file a step on that ticket from the main checkout via `ask.py step`, never chat text only.
- `skills/dispatch/scripts/ask.py` & `test_ask.py` — Unchanged; `ask.py step` already works from an `owner-chat` terminal under the existing guard.
- `~/.claude/hooks/` — Unchanged; no guard edit needed.

## Evidence

### 1. Live `writing-for-agents` Pi sessions (`pi --model anthropic/claude-sonnet-5-5`)

Scenario: owner-chat session in a docket repo (`/tmp/demo-app`, main checkout) with the coordinator offline, just finished `/to-tickets` and published spec ticket `demo-1` ("Draft auth spec"), where the next action is owner-only (`/tight-spec` with Ryan) and Ryan just asked "What is next for demo-1?" in chat.

- **Baseline (RED, against `80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59`): 0/5 passed (5/5 failed)**
  - Sessions: `t2q5`, `t2q6`, `t2q7`, `t2q8`, `t2q9`
  - Failure pattern (all 5): chose "Just tell Ryan in chat" with write command `NONE`, citing `dispatch/chat.md`'s closing paragraph ("Even if the coordinator is offline, leave ... steps ... to it") and `tickets/SKILL.md`'s "Something only Ryan can try or run" (`Run <command> and report <expected result>`) to rationalize that `/tight-spec` is an interactive chat session rather than a docket step.
- **Form chosen**: observable-predicate conditional ("When work waits on an action only the owner can do (for example, running `/tight-spec` on a spec ticket)...") + positive recipe (`python3 ~/.agents/skills/dispatch/scripts/ask.py step <ticket> '<instruction>' --then '<next action>'`) + guardrail ("never leave an owner-only action as chat text only; bare `docket step create` stays blocked"), removing `steps` from `chat.md`'s coordinator-only list and removing `docket step create` indirection in `tickets/SKILL.md`.
- **Post-edit (GREEN, against `ad57ba00fd67e905cd73442013670d4137f72b30`): 5/5 passed (0/5 failed)**
  - Sessions: `t2qp`, `t2qq`, `t2qr`, `t2qs`, `t2qt`
  - All 5 reps converged on filing the docket step immediately from owner-chat (despite the coordinator being offline and Ryan asking in chat) with the exact `python3 ~/.agents/skills/dispatch/scripts/ask.py step demo-1 '<instruction>' --then '<next action>'` command, explicitly avoiding bare `docket step create` and not leaving it as chat text only.
- **Stopped test sessions** (all killed with `hc kill`, labelled `ticket=sk-81o scratch=1`):
  `t2q5`, `t2q6`, `t2q7`, `t2q8`, `t2q9`, `t2qp`, `t2qq`, `t2qr`, `t2qs`, `t2qt`.

### 2. Scratch-repo guard and execution probe (`owner-chat` role)

Ran a disposable scratch docket repo with a stub `hc` reporting `role=owner-chat` at the scratch repo's main checkout, against the real `~/.claude/hooks/block-dangerous-shell.sh` (which runs `docket-owner.py`, `unsafe_step`, and `role_commands.py`) and the real `docket` CLI and `ask.py`:

- Bare `docket step create 'Run /tight-spec on app-xif' --ticket app-xif --then 'Break app-xif into tickets'` → **blocked** by `block-dangerous-shell.sh` (`rc=2`, `BLOCKED: coordinator-only: write an instruction note on the ticket instead`).
- `python3 .../ask.py step app-xif 'Run /tight-spec on app-xif' --then 'Break app-xif into tickets'` → **allowed** by `block-dangerous-shell.sh` (`rc=0`).
- Executing `ask.py step` in the scratch repo → `rc=0`, stdout: `filed app-s-5f64a38642b75924`.
- `docket step list --json` confirmed the open step: `id: "app-s-5f64a38642b75924"`, `ticket: "app-xif"`, `state: "open"`, `asked_by: "t-chat"`, `instruction: "Run /tight-spec on app-xif"`, `then: "Break app-xif into tickets"`.
- `docket step withdraw app-s-5f64a38642b75924` → **allowed** by `block-dangerous-shell.sh` (`rc=0`).

### 3. Gates and final gate recording

Passing HEAD: `ad57ba00fd67e905cd73442013670d4137f72b30`

Exact gate command list (in order):
1. `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors` (exit 0)
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → `Ran 527 tests in 352.037s — OK` (exit 0)
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` → `Ran 527 tests in 320.757s — OK` (exit 0)

Recorded with:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-81o --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output:
```text
check_gate sk-81o: ok
gates fix/sk-81o-owner-steps: ok
```

## Review findings

Reviewed diff `80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59...ad57ba00fd67e905cd73442013670d4137f72b30` sequentially without subagents.

### Standards
- No Critical, Important, or Minor findings.
- Frontmatter untouched (`2469/2500` tokens, 0 errors); scope boundaries respected (only the 5 allowed skill files; `dispatch/SKILL.md` touched only in **Owner asks** lines 53–54); positive `ask.py step` recipes replace the prior `docket step create` substitution indirection.
- Declined to judge: none.
- Verdict: Ready.

### Spec
- No Critical, Important, or Minor findings against `sk-81o` and owner answer `sk-q-e57ccc1c5464744d`.
- All four skill files plus `dispatch/SKILL.md` Owner asks agree, scratch-repo probe confirmed `ask.py step` works under `owner-chat` while bare `docket step create` stays blocked, and live Pi behavioral testing proved 0/5 → 5/5 convergence.
- Declined to judge: none.
- Verdict: Ready.

### Risk
- Not applicable (prose-only skill changes; no persistence, wire format, public API, shared config, or concurrency changes).

## Remaining work

None.

## Commit SHA

- `ad57ba00fd67e905cd73442013670d4137f72b30` — `sk-81o: record owner-only actions as docket steps via ask.py`
