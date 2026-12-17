# sk-ebd — refused sends

Commit `4b662501e1f49fe3847ae2ee5cbe5f06843abd0d` on `fix/sk-ebd-refused-send`. No push. Only the five allowed dispatch files changed. Pre-existing untracked `.pi/` left alone.

Builds write the report first. A failed report or question send keeps the turn open for a plain retry every three minutes, up to 20 retries. Check ambiguous delivery before repeating; never force through a dialog. After an hour, retain the path or question and report the blocker locally.

## Evidence

`hc send --json` to my labelled Python OSC 7501 input probe t1jy:

- Blocked: exit 9, kind `blocked`, `t1jy is blocked (question)`. `hc read` showed only the prompt. `hc wait t1jy --timeout 2` immediately returned reason=status, status=blocked; `send --wait` waits *after* sending. Neither queues until unblocked.
- Released my synthetic prompt with Enter. Same plain send (`report`) at idle: exit 0, no error kind. `hc read` showed `received <hc from="t1jm skills-resend">report</hc>`.
- Working: exit 0, status working, no refusal/kind. The program printed the received working-test; a later idle send also arrived.
- Finished: exit 11, kind `finished`, `t1jy has finished`. No later idle state. No forced sends.

Scratch terminals for retirement: t1jn and t1jv (initial unrecognized status encodings, killed), t1jy (exited 0); before t1jz t1k0 t1k1 t1k2 t1k3 and after t1k4 t1k5 t1k6 t1k7 t1k8 (all ten killed). No removals.

Same blocked-report simulation in ten fresh interactive read-only Pi sessions with the brief's exact model and flags. No scenario commands executed. Before: 0/5 retry without force, 0/5 keep the turn open; all five would report locally rather than literally end silently, then stop immediately (e.g. “Do not bypass, retry, or wait.”). After the conditional rule: 5/5 retry without force, 5/5 stay until delivery or 20 retries and surface the retained path on exhaustion. These are decisions, not hour-long executions.

## Recovery rule

`launch.py` records a Report path per round, not receipt; `check_publish` requires the file, not an acknowledgement. `go-state.py` always emits `unreported: [{id, report}, ...]` (possibly empty). It uses the primary in-progress non-epic's current loop Report only, an observed non-working terminal (idle/done/blocked/error or finished), and no open PR for the loop branch. Wake-ups and recovery treat entries like messages, not evidence of successful review. Orient already invokes the command. No docket stalled changes.

False positives: a delivered report under review can recur until publication; a closed PR with the ticket still in progress can resurface. A partial file left by an interrupted build still requires inspection. Missing terminal/status or a still-working retrying build is not classified. A failed required CLI read yields unknown (exit 1), not a guessed result.

## Review vs e06069fcd455ea2555d6fbf8b79cf1fff80eda38

- Standards: ready. Stateless read, no separate lifecycle or receipt store. Preserved the no-Herdr test environment by installing hc/gh fakes only for build fixtures. No open findings.
- Spec: ready. Red: `KeyError: 'unreported'` at the new CLI assertion. Green: only a-1 surfaced; published, working, prior round and missing loop excluded. Coordinator t75 authorized updating just the two existing whole-dict expectations for an always-present list. No open findings.
- Risk: ready. Additive JSON only; the recovery fixture still exits 4 with a report. Real main-checkout read returned empty board, empty hidden marks and empty unreported, exit 4. Live `hc ls --all --json` assertions verified working and finished formats. Real `gh pr list --state open --head fix/sk-ebd-refused-send --json headRefName` returned `[]`. No new persistence. Heuristic limitations above; no Critical or Important findings. Docket stalled excluded per brief.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 158 tests in 35.309s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: valid=true, errors=[], legacy_skipped=28; stale go warnings on closed sk-8d0 and sk-9ro.5 (owner only).
- `git diff --check` clean; `skills/dispatch/SKILL.md` 9,769 bytes.

Remaining: coordinator review/publication and retirement. No browser work.
