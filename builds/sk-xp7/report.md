# sk-xp7 — ready for coordinator verification

Commit `fc7f77458334153cea6cfc3697d0a86b3e4c856a` on `fix/sk-xp7-guard-tests-approval-record`. Only `pi/house-guard/test.ts` changed. No production edits, push, PR or Herdr terminals. Pre-existing untracked `.pi/` untouched.

## Red → green

Baseline: 306 ok, 26 FAILED. Installed `block-dangerous-shell.sh` calls `merge-approval.py`: for implicit targets it runs `gh repo view --json url` in the command cwd, then resolves the configured checkout by Git origin and runs `docket pull show URL --json` there. The scratch PATH had a question-only docket stub. The new stub requires the scratch checkout, exact target and flags. The scratch hook now tests silent exits 0 and 2 directly, including Pi's exact fallback message.

All 26 formerly failing checks passed after the change, grouped in original order. S1–S7 below each carry the full head pin: `42 --squash`, `true && /usr/bin/gh pr merge -sd 42`, quoted URL `-d`, URL `--merge`, `-R example/project --subject 'release 43' 42`, global `--repo=example/project`, trailing `42 --repo example/project`.

- 1 PASS: missing docket — old expected “Could not read merge approvals” instead of “Could not read approval”.
- 2–10 PASS: empty, open, written no, written accept, text, wrong number, wrong repo, scalar evidence, incomplete acceptance — fake rejected pull show before validation. Replaced with missing verdict, numeric approved, wrong reason, boolean version, extra key, wrong number, wrong repo, missing head and moved head.
- 11 PASS: malformed JSON — old stub never served malformed output and expected obsolete wording.
- 12–18 PASS: no approval S1, S2, S3, S4, S5, S6, S7 — lookup failed instead of returning approved:false.
- 19–25 PASS: approved S1, S2, S3, S4, S5, S6, S7 — lookup failed instead of returning the exact five-key allow.
- 26 PASS: leading `cd <repo> && gh pr merge 42` with pin — same failed lookup after cwd resolution.

Additional refusals: stale approval even with updated pin, nonzero exit despite valid allow stdout, duplicate JSON key, missing/duplicate pin and deferred `--auto`. Moved head, missing head and lookup failure now exercise the installed guard instead of a simulation.

## Review against d310159606a8fdb0af46e8b9fc1e27a309f271dc

- Standards: ready. Existing scratch helpers and verdict assertions, no unrelated changes. No open findings.
- Spec: ready. All spellings retained, old approval read removed, silent refusal checked independently. No open findings.
- Risk: ready. Fixture wire format only; isolated HOME, XDG roots, local origin lookup and restricted PATH. No real approvals or remote calls. No open findings. Actual docket/GitHub integration outside this test-only ticket.

## Final gates

- `nice -n 19 node pi/house-guard/test.ts`: 336 ok, `all ok`, exit 0.
- `rg -n 'questions.json|history' pi/house-guard/test.ts`: no matches (exit 1).
- `nice -n 19 python3 pi/house-guard/live.py` (exit 0):
```
refused .git/docket/go/demo-1: BLOCKED: docket-owner.py: Docket: ask the owner through a docket question.
allowed notes.md: Successfully wrote to notes.md
refused .git/docket/approvals/demo/42/head.json: BLOCKED: docket-owner.py: Only the docket window writes approvals. The owner approves on docket's Pull requests tab.
```
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `nice -n 19 docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`.
- `git diff --check`: clean.

Remaining: coordinator verification, publication and ticket closure. No build work outstanding.
