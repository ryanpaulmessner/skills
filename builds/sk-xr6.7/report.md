# sk-xr6.7 report: phase-2 factory runner spec (draft)

Status: complete. A draft for owner approval. No code and no tickets.

## What changed

Branch `docs/sk-xr6.7-runner-spec`, base 7cd1a9c:

- `docs/specs/factory-runner.md` (a8c49c5), the spec:
  - Goal, Why, and Evidence from phase 1 (the closing note's tally and its four gaps, plus a dated recount).
  - A paths table naming what moves to the runner, and Non-goals.
  - 33 decisions.
  - 21 acceptance checks split into general, watch (W), skills (S) and other repos (R).
  - Verification plan, Ask-first boundaries, six **Decisions for the owner** (D1 to D6), and Left to the builder.
- `docs/specs/factory-runner.design.md` (6593d48), the design pack:
  - **Data:** the records the runner reads and writes, with marked additions, a change table and example lines.
  - **State:** Now (the blueprint from `factory.yaml` and `FACTORY_STEPS` from `launch.py`) and two Proposed machines (per-build and per-repo), each checked by TLC, with rules and mutants.
  - **Flows:** six sequence diagrams.
  - **UI:** skipped with its test.
  - **Appendix:** the full TLA+ model, config and view files, so they are not lost the way the fork's were.

Coverage:
- **Interview answers.** Every owner answer is marked with its question ID: Q1 to Q10, including all eleven Q10 defaults.
- **Location.** sk-q-6ecfcbdaf8207800 supersedes Q7: the `rpmessner/foreman` repo, written from scratch, at `~/dev/utils/foreman`. sk-k6c blocks the first build ticket, per sk-q-9c758ac40537f025.
- **Survey picks.** 3 (port of `Foreman.Fsm`), 4 (machines generated from the blueprint, with a digest and the fork's house rules) and 9 (non-negotiables) are in the spec. It also uses picks 1, 2, 5 and 6 where the runner depends on them.
- **Choices left to me, each with a reason:**
  - Mix project folder: the repo root, app `:foreman` (d11).
  - Worker set and names: reviewer, briefer, writer, answerer, recovery, follow-up, presenter (d17).
  - Verdict record (d21), hold and recovery records (d22) and runner lines (d23).
  - Learning of docket events: notices wake the runner, polling decides (d9).
- **Efficiency options.** All 17 are judged adopt, trial or skip (d33).

## Evidence

- `python3 scripts/check.py`: exit 0 (`68 skills … 0 errors`).
- Recorded gate: `closeout.py gate sk-xr6.7 --gate 'python3 scripts/check.py'` → `gates docs/sk-xr6.7-runner-spec: ok`. `gates.json` tip is 6593d487879fcb63eff6ed5e4807aae647908d0a.
- **TLC, per-build model** (`statechart`, scratch `/tmp/sk-xr6.7-statechart/`):
  - 1,046 distinct states, 2,888 steps.
  - All six rules plus NoDeadlock hold.
  - Six mutants each break the expected rule: no Approve guard, visible skips try-it, visible skips design, head change kept without review, report straight to publish, select without Go.
- **TLC, per-repo model:** 40 states and both rules hold. The mutant without the fresh read breaks `DriveOnlyWhenClear` in 5 steps.
- **Appendix check:** I extracted the appendix blocks from the committed pack into `/tmp/sk-xr6.7-verify/` and reran them. The results matched: same state counts, the same chart arrows (diffed) and the same rules held.
- **Stage-log recount:** a read-only parse of every `loop.md` in the skills and docket main checkouts at draft time.
  - Rows: 687, with 0 off-graph.
  - Starts against ends: skills 41/32, docket 39/32.
  - Review exits in the same second as review entry: 33 of 38 (skills) and 46 of 53 (docket).
  - Since the closing note, docket logged 5 try-it passes, 2 design rounds and 1 recovery event.
  - The spec gives the note's figures as the evidence and the recount as a dated update.
- Mermaid was not machine-checked: no `mmdc` is installed, and installs are off limits. I reread every block for syntax. The two Proposed charts are the statechart tool's own output.

## Review (code-review, this session)

**Standards.**
- *Fixed:* the owner's name and home paths are absent (`/home/` and `Ryan` are not in either file).
- *Fixed:* every owner decision cites its question ID. Agent calls are marked and give their reasons.
- *Fixed:* long prose lines were reflowed, and decision cross-references were renumbered and rechecked after I inserted d25.
- *Open (minor):* table rows run long, as in `factory.md`.

**Spec (brief Done when).**
- *Met:* Q1 to Q10 and the survey picks are covered, the evidence and its gaps are stated, there are acceptance checks for W, S and R, and Decisions for the owner are listed.
- *Met:* the pack has Data, State and Flow views.
- *Fixed during review:* `launch.py round` from review logs `correct`, so no procedure can log review → build. Spec row 20 needs that step for a sent-back verdict. It is added as the fifth script addition in d7, and the pack's FACTORY_STEPS note now says so.
- *Fixed during review:* owner instructions (`pending_instructions`) had no home without a coordinator. Added d25: a stop becomes a hold, and anything else goes to a recovery agent.
- *Fixed during review:* records PR timing. It happens at epic close, as today (d24).

**Risk.** This is a docs-only diff.
- The spec proposes wire formats: the verdict front matter, hold and recovery fields, and `- Runner:` lines. All are additive and ignored by today's `parse_stage_log`.
- d31 closes the largest risk: the runner is not a harness, so every command it runs must pass the house hooks, or `gh pr merge` would bypass the Approve-at-head guard.

## Not verified (assumptions the spec marks as probes)

- Whether `hc send` to a plain (non-agent) program delivers one clean line per message. The verification plan makes it a probe in the first runner build ticket. Polling is the fallback.
- That OFS's factory check accepts workers that no stage names. The phase-1 check walks "workers exist", and this was not run against a factory that has them.

## For the coordinator

- **Six owner questions to file**, from the spec's Decisions for the owner:
  - D1: the factory changes under the runner.
  - D2: how a repo's mode changes.
  - D3: form-engine is parked, against the done bar.
  - D4: the reviewer's model and account.
  - D5: covered-repo notices.
  - D6: where runner tickets live.
- **Discovered work, for to-tickets after approval:**
  - In skills: the five script additions in d7, `x-runner` rows and check rules in `factory.yaml` (d12, d13), and seven worker files (d17).
  - The coordinator logging review entry and events during phase W (d29).
  - The approval-latency notice (efficiency option 2) as a docket or Herdr ticket.
  - Builder `worker.md` says "Your coordinator is the Claude Code session". In phase S that address is the runner, so the wording needs a change then.
- No terminals were started and none need removal.

## Commits

- a8c49c5 docs(sk-xr6.7): draft phase-2 factory runner spec
- 6593d48 docs(sk-xr6.7): design pack for the factory runner with model-checked machines

## Final gate

Command list, in order: `python3 scripts/check.py`. It passed at HEAD 6593d487879fcb63eff6ed5e4807aae647908d0a.
