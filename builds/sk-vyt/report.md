# sk-vyt — approval record

Built and tested against fixtures. Hold for the coordinated cutover. No push, PR, merge or installation. No scratch terminals. Branch `feat/sk-vyt-approval-record` includes local `main` cdbc08b87c43d094a48610b869ef533846e10023 (already an ancestor). No tracked changes left; pre-existing untracked `.pi/` untouched.

- 1265053: build and records approvals use one strict live record; remove chat and approval-question paths. Update CLI tests and guidance.
- 0148abe2dfcad89371c37123f4a9bf587b57b240: refuse a redirected GitHub CLI repository before printing a numbered merge.

Before: manually compare the last accept entry and `headRefOid`, read a watch receipt, or use chat outside config. After: from the main checkout run `python3 "$D/closeout.py" approved <ticket>` or `python3 "$D/closeout.py" approved --pull <url>` and run only the immediate pinned command printed. Missing and stale both direct Ryan to press Approve on docket’s Pull requests tab for the current head. Outside config the owner line now says “Outside docket config: add this repo to docket, then press Approve on its Pull requests tab.” No UI change or browser work.

## For docket

- The ticket's allow rule matches the spec. `closeout.py` requires the main checkout in `repos`, a canonical URL matching its single GitHub origin, and `gh repo view --json url --jq .url` matching the target repo. `docket pull show URL --json` (10 s timeout) owns uniqueness across configured checkouts, live URL, OPEN, head and receipt. Build discovery adds `headRefOid` to `gh pr list` as a refusal-only comparison. No separate `gh pr view` for authorization. For a records PR there is no independent pin supplied: the record supplies the literal pin. The command is printed, never executed.
- Watch-only stays refused, including with a positive fixture. `repos` wins for the same path. Removed `--approved-in-chat` from both commands. Agents can no longer merge outside docket config. No question fallback. `question ls` remains only for unrelated pending owner asks during `retire --keep`.
- Coordinator clarification: `retire` authorizes nothing. MERGED cannot return the OPEN-only allow. After merge, check MERGED, branch/base, sync and existing ancestry, not approval. Precisely: `verify_merged` checks the local branch tip is an ancestor of synced HEAD if the branch exists; it does not separately fetch a merge SHA. Unchanged builds retain the no-PR path. OPEN and CLOSED-unmerged still refuse.
- Installation difference: ticket proposes docket first, then merging held PRs under old checks. Spec lines 33–34 and 152–156 call for paused merges, readers before writers and agreement before resuming. Reconcile sequencing with docket coordinator before acting. No changes after owner approval. Installed `docket pull show --help` still describes legacy watched history plus nested verdict; that output intentionally refuses.

## Fixture comparison

`skills/dispatch/scripts/test_closeout.py`, CLI against fake docket/gh. The positive fixture is the spec's exact compact JSON. Allow prints `gh pr merge 7 --merge --match-head-commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`. Refuse means exit 2, no authorized command. The malformed/negative table runs with a matching answered accept present. Red first: old CLI refused the positive with “no answer” and printed a merge on empty record with matching question; old retire required an accept. Green results below are fixture results, not a live cross-guard comparison.

| Case | Expected | Observed |
|---|---|---|
| Exact v1 build, older merged PR also present | allow | allow |
| Exact v1 records, no loop | allow | allow |
| Records trailing garbage | refuse | refuse |
| Empty stdout, matching answered question | refuse | refuse |
| approved false | refuse | refuse |
| approved numeric 1 | refuse | refuse |
| head null | refuse | refuse |
| head short | refuse | refuse |
| head uppercase | refuse | refuse |
| valid head differs from build list head | refuse | refuse |
| stale negative | refuse | refuse |
| missing negative | refuse | refuse |
| wrong pull URL | refuse | refuse |
| version 2 | refuse | refuse |
| version string 1 | refuse | refuse |
| version true | refuse | refuse |
| version 1.0 | refuse | refuse |
| wrong reason with true | refuse | refuse |
| extra key | refuse | refuse |
| missing reason | refuse | refuse |
| duplicate approved (false then true) | refuse | refuse |
| two objects | refuse | refuse |
| trailing text | refuse | refuse |
| legacy nested verdict | refuse | refuse |
| array | refuse | refuse |
| nonzero with stderr and valid stdout | refuse | refuse |
| nonzero empty stderr and valid stdout | refuse | refuse |
| timeout after valid stdout | refuse | refuse |
| unconfigured | refuse | refuse |
| watch only | refuse | refuse |
| same path in repos and watch, mixed-case SSH origin | allow | allow |
| different origin | refuse | refuse |
| multiple origin URLs | refuse | refuse |
| gh default differs, build | refuse | refuse |
| gh default differs, records | refuse | refuse |
| URL trailing slash | refuse | refuse |
| URL query | refuse | refuse |
| URL leading zero | refuse | refuse |
| URL HTTP | refuse | refuse |
| no candidate | refuse | refuse |
| already merged | no command | no command |
| retire OPEN | refuse | refuse |
| retire CLOSED | refuse | refuse |
| retire MERGED without approval read | retire | retire |

## Standards

Reviewed against cdbc08b, house rules and baseline. No findings. Existing plan/step and CLI seams retained; one shared verdict check. Dispatch SKILL shrank 9,790 → 9,751 bytes (limit 9,800). No new skills or descriptions.

## Spec

No open implementation findings. The retire conflict was resolved with t75 as above. `rg` found no production reader of question history for merge approval in skills or pi. Orient already excludes merge approvals from owner questions. No fresh-session battery per brief.

## Risk

One Important finding fixed: `closeout.py:291` — GH_REPO or a different gh default remote could direct the printed number elsewhere. Both CLI forms incorrectly printed a merge in the redirected-target test before 0148abe. After fix, focused `-k redirected -k approved_records`: `Ran 2 tests ... OK`. Level 4 CLI evidence: wrong target refuses before pull lookup; valid record prints only the checked pin. No open code findings. Live server race enforcement and installed guard agreement are deployment checks, not established by the fixtures.

## Final gates

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → `Ran 212 tests in 78.875s`, `OK`.
- `nice -n 19 python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- Main checkout `docket check` → `{"valid":true,"errors":[],"legacy_skipped":28,"warnings":["sk-1el: claimed, nothing running"]}`.
- `git diff --check cdbc08b87c43d094a48610b869ef533846e10023...HEAD` clean. Bytes: dispatch SKILL.md 9751, global.md 1984, closeout.md 7243, scripts/test_closeout.py 45503, scripts/closeout.py 28681, tickets SKILL.md 7068.

## Remaining

- Coordinator to ticket `pi/house-guard/test.ts:443`, a simulated legacy shell hook comparing `questions.json` final history head to `gh pr view`, left unchanged per t75. Not a production reader.
- Docket coordinator: run extended `verify-merge` across installed paths before resumption; no zero-mismatch claim from fixtures alone. Coordinator owns publication and closure. Check unrelated sk-1el warning and reverify if main advances before owner approval.
