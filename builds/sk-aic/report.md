# Build report: sk-aic

## What changed
- `skills/dispatch/scripts/ask.py`:
  - Added `record_kind`, `norm`, and `same_ask` to compare incoming CLI asks against open records by kind, title, and ask (for questions) or instruction (for steps) after trimming whitespace.
  - Updated `Conflict` to carry the conflicting pending record and validated `record_id(records[0])` before raising `Conflict`. Preserved `file_or_reuse`'s existing return shape, `matches=`/`replace_owner=` behavior, and `Conflict` message for `closeout.py` retire callers.
  - Updated `main()` so a different open question or step on the ticket exits with code `2` (matching `closeout.py` and `instruct.py`) and prints a refusal naming the open record ID and the withdraw-then-combine path (`docket question withdraw <id>` or `docket step withdraw <id>`).
  - Kept `reused <id>` (exit `0`) for an identical ask; for an open pull request, kept exit `0` and `reused <id>` with `(new ask not filed; open pull request is the ask)`.
- `skills/dispatch/scripts/test_ask.py`:
  - Updated the fake `docket` script to record `kind`, `title`, and `ask` on created questions and added `code=` support to `AskTest.cli`.
  - Added/updated CLI tests for: (1) different question while a question is open (title, ask, and kind variants → exit 2, names open ID and `docket question withdraw`, nothing filed); (2) same question including whitespace differences → `reused`, exit 0; (3) different step while a step is open → exit 2 with `docket step withdraw`, and same step with whitespace differences → `reused`, exit 0; (4) open pull request (`in_review` and pull hold) → exit 0, `reused <id>` with message stating the new ask was not filed and the pull request is the ask; and cross-kind open step blocking a question with exit 2.
- `skills/tickets/SKILL.md` and `skills/dispatch/SKILL.md`:
  - Updated the Owner asks `reused` sentences so agents know `reused` applies only to the same ask or an open pull request, and a different open question or step is refused and must be withdrawn and combined into one ask.

## Commit
- `e65eb96015fe1c0ff4d23b3db4ba701dc6c16d87` on `fix/sk-aic-ask-reuse` (`sk-aic: refuse different open asks in ask.py instead of printing reused`)

## Evidence
- **TDD RED → GREEN (`test_ask.py`)**:
  - Before `ask.py` changes: 6 failures across the 4 new/updated behaviors (exit 0 instead of 2 on different question, different step, and step-blocks-question; missing `not filed` on pull request reuse).
  - After `ask.py` changes: `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_ask.py'` → 15 tests OK.
- **Reference text lookup check (`writing-for-agents`)**:
  - 5 fresh read-only Pi sessions (`--provider google-ai-ultra --model gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) read `skills/tickets/SKILL.md` and `skills/dispatch/SKILL.md` and answered what happens when `app-1` has open `app-q-1` and a build asks a different question:
  - Result: **5/5 converged** (`t2jt`, `t2jv`, `t2jw`, `t2jx`, `t2jy`) — all 5 reported that `ask.py` refuses the different question, gave `docket question withdraw app-q-1` followed by one combined `ask.py question app-1 ...` ask (no second ask or owner hold), and stated `reused` applies only when the same ask or an open pull request already counts.
  - Note: First 5 attempts (`t2jn`, `t2jp`, `t2jq`, `t2jr`, `t2js`) defaulted to Codex and hit `Codex error: The usage limit has been reached` before answering; all 10 scratch sessions (`t2jn`, `t2jp`, `t2jq`, `t2jr`, `t2js`, `t2jt`, `t2jv`, `t2jw`, `t2jx`, `t2jy`) were stopped with `hc kill` and confirmed `state: finished` (left for coordinator removal).
- **Full gates at `e65eb96015fe1c0ff4d23b3db4ba701dc6c16d87`**:
  - `python3 -m unittest discover -s skills/dispatch/scripts` → Ran 473 tests in 309.171s, OK.
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` → Ran 473 tests in 296.918s, OK.
  - `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- **Recorded gate command**:
  ```sh
  (cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-aic --gate "python3 -m unittest discover -s skills/dispatch/scripts" --gate "uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts" --gate "python3 scripts/check.py")
  ```
  Output:
  ```text
  check_gate sk-aic: ok
  gates fix/sk-aic-ask-reuse: ok
  ```

## Review findings (against `e53e604759d56eb01a230d13b9f380a1fed5c008`)
- **Standards**: 0 Critical, 0 Important, 0 Minor. Python 3.9 compatible, scoped strictly to allowed files, `scripts/check.py` passes with 0 errors.
- **Spec**: 0 Critical, 0 Important, 0 Minor. All four CLI cases, exit code 2 refusal convention, `closeout.py` compatibility, and skill text updates match `sk-aic` and the brief.
- **Risk**: 0 Critical, 0 Important, 0 Minor. `file_or_reuse` signature, return tuple, lock scope (`dispatch-ask.lock`), and `closeout.py` `Conflict` message are preserved; `record_id(records[0])` now validates IDs before raising `Conflict`, keeping invalid-record failures as exit 1.

## Remaining work
None. Ready for coordinator publication and cleanup of the 10 stopped scratch terminals (`t2jn`, `t2jp`, `t2jq`, `t2jr`, `t2js`, `t2jt`, `t2jv`, `t2jw`, `t2jx`, `t2jy`).
