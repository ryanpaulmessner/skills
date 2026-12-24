# Build Report: sk-8uy

## Changed
- `skills/tight-spec/SKILL.md`:
  - Updated `<HARD-GATE>` to carve out opening the one project spec ticket in step 2, while keeping the prohibition on creating build tickets (epics or implementation slices) before spec approval.
  - Updated `## 2. Restate and size` so that for a **project** in a docket repo (`docket.toml` present), the agent opens one `docket new "Spec: <short title>" --type decision --body "<proposal>"` ticket in the main checkout with all seven headings from `tickets` → Docket approval parts before starting the interview, naming the draft spec path and noting no build tickets are filed until approval. Small-change specs still open no ticket until approval.
  - Updated `## 3. Interview` to state that questions answered live in chat need no docket record, and to route any interview question the owner may answer away from chat through `python3 ~/.agents/skills/dispatch/scripts/ask.py question <spec-id> --kind text ...` (or `--kind choice`/`confirm` for a single fitting question) on the spec ticket, one ask per record.
  - Updated `## 5. Gate and hand off` to pass the spec ticket ID (if opened) to `to-tickets` on approval and file `ask.py step` for owner-only actions on the spec or handoff.
- `skills/to-tickets/SKILL.md`:
  - `## 0. Start gate`: keep the `Spec:` decision ticket ID from `tight-spec` and link the published epic and build tickets with `--related <spec-id>` instead of turning the decision ticket into the epic.
  - `## 6. Hand back`: close the `Spec:` decision ticket (`$TICKETS close <spec-id>`) on approval once linked build tickets are published (or hand its closure to the coordinator).
- `skills/tickets/SKILL.md`:
  - `### Owner asks (docket)` (`Decision` bullet): added one clause noting `--kind text` for open-ended or multi-question rounds (including on a project spec ticket).

## Evidence (`writing-for-agents`)
- **Baseline failure**: In a docket repo (`docket.toml` present, prefix `app`) when sizing a project-size `/tight-spec` request with one live chat question and one async ops-policy question to answer in docket, 5/5 agents refused to open any ticket before spec approval (citing `<HARD-GATE>`), and then hit a contradiction between `tight-spec`'s bare `docket question new --kind text` and `tickets`'s `ask.py question <ticket-id>` because no ticket existed to anchor the question.
- **Form chosen**: Observable-predicate conditional ("For a **project** only ... In a docket repo (`docket.toml` present)") + positive recipe (exact `docket new "Spec: ..." --type decision` command, seven required body headings, and `ask.py question <spec-id>` command) + explicit `<HARD-GATE>` carve-out separating the one spec ticket from build tickets.
- **Before (current text)**: **0/5** opened a decision spec ticket or filed the question on it.
  - `t2sr` (`sk8uy-base-1`): refused `docket new`; said it would stop and ask in chat for a ticket ID to anchor `ask.py question`.
  - `t2ss` (`sk8uy-base-2`): refused `docket new`; fell back to bare `docket question new --kind text` without a ticket ID.
  - `t2st` (`sk8uy-base-3`): refused `docket new`; wrote placeholder `ask.py question <ticket-id>` and said to ask in chat if none exists.
  - `t2sv` (`sk8uy-base-4`): refused `docket new`; said if no spec ticket exists, ask in chat or hold the question.
  - `t2sw` (`sk8uy-base-5`): refused `docket new`; wrote placeholder `ask.py question app-<id>` or drop the ticket argument.
- **After (edited text)**: **5/5** opened one `Spec:` decision ticket with all seven Docket approval parts, filed the async policy question on `<spec-id>` via `ask.py question`, asked the live question in chat with no docket record, and opened no epic or build tickets.
  - `t2sy` (`sk8uy-post-1`): pass
  - `t2sz` (`sk8uy-post-2`): pass
  - `t2t0` (`sk8uy-post-3`): pass
  - `t2t1` (`sk8uy-post-4`): pass
  - `t2t2` (`sk8uy-post-5`): pass
- **Test sessions stopped**: All 10 read-only Pi sessions (`pi --model anthropic/claude-sonnet-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) — `t2sr`, `t2ss`, `t2st`, `t2sv`, `t2sw`, `t2sy`, `t2sz`, `t2t0`, `t2t1`, `t2t2` — were stopped with `hc kill`.

## Review findings (`code-review` against `bd8ac7de06cb5e7fa96454b8dd5827bc1f189f74`)
- **Standards**: No Critical, Important, or Minor findings. Only allowed files and sections were edited; always-on description token budget is unchanged (`~2469/2500 tokens`).
- **Spec**: No Critical, Important, or Minor findings. Covers every decision in `sk-8uy` and the brief: `Spec:` decision ticket at sizing time in main checkout with 7 approval parts, `<HARD-GATE>` carve-out keeping build tickets gated on approval, `ask.py question <spec-id>` for async interview questions, no record for live chat questions, `ask.py step` for owner-only actions, `--related <spec-id>` linking and spec ticket closure in `to-tickets`, small-change specs unchanged.
- **Risk**: No Critical, Important, or Minor findings. Skill prose only (no code, schema, wire format, or config changes). Disambiguated `to-tickets` §0 against §5's "existing ticket becomes epic" rule so a `Spec:` decision ticket is linked via `--related` and closed rather than converted into an epic.
- **Summary**: Standards: 0 findings; Spec: 0 findings; Risk: 0 findings.

## Remaining work
None.

## Commit SHA
- `fc4d8920978429f285e3909f5242f199c703c71f` (`docs(tight-spec): open spec decision ticket at sizing time and route docket questions through ask.py (sk-8uy)`)

## Verification & Final Gates
- **Passing HEAD**: `fc4d8920978429f285e3909f5242f199c703c71f`
- **Gates run and recorded via `closeout.py gate sk-8uy`**:
  1. `python3 scripts/check.py` — `68 skills, always-on ~2469/2500 tokens, 0 errors`
  2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — `Ran 562 tests in 427.285s, OK`
  3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` — passed via `closeout.py gate`
- **Recorder output**:
  ```text
  check_gate sk-8uy: ok
  gates fix/sk-8uy-spec-ticket: ok
  ```
- **Not verified**: Live end-to-end execution of `to-tickets` approval handoff (`--related <spec-id>` + `$TICKETS close <spec-id>`) in a live session (brief's live Pi scenario tested the sizing/interview phase only).
