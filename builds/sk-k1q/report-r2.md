# sk-k1q round 2 — ready for coordinator review

Branch `chore/sk-k1q-docket-queries` in `/home/rpmessner/dev/utils/docketqueries`. No push, PR, merge, child agents or scratch terminals. No tracked changes left; `.pi/` untracked as at start. Ticket in progress; coordinator owns closure.

## Changes and evidence

- `e6ad84474bba4aaa3ffa142afb75c006ed195d4b` hp7.1: `go-state.py` projects one `stalled --json` result. Retirement filters docket's finished epics to affected parents. CLI tests failed first on the legacy queue read and on a false retirement notice. New answers cover an immediate duplicate hold, open grandchild, manual checks, hidden-mark precedence and unknown report history. Old shape retains the full legacy calculations, including round 1 fixes and retirement's direct-child fallback.
- `52cf216d2db3e40e7eb6a18bfa0e8ff76cada625` hp7.3: `loop_record.read` serves launch, closeout and legacy board report discovery. Removed repeated Design extraction and launch phase derivation from callers. Regex and phase reconstruction only for old docket. No writer changes. Tests failed first on ignoring the queried phase and accepting invalid JSON shape. Real scratch docket passed parked round → publish; new docket rejects appended duplicate Report (`duplicate or empty Report`, exit 2), so the override test explicitly uses the legacy reader after appending. No fallback for that error.
- `05ed64f68069f0c49f811c565b61f510bfda6a5d` hp7.2: launch requires exit 0, v1, complete true and empty gaps. Exit 1 prints subject, reason and item; other failures refuse. Test initially tried question show rather than showing the gap. Launch no longer compares question approval fields except for legacy docket. Publication still needs question details for selected images. No body check changes.
- `d3726f203a498839cfbca40a601f94838bfcd358` hp7.4: approval requires the tracked checkout to equal the working directory. Guard paths supplies config location for closeout and legacy foreign dependency lookup. Local origin/config inference only for legacy docket. Tests initially accepted a watch-only target and ignored a relative config. Current tests retain gh target, five-field pull show, and exact head checks.

## Board comparison and contract differences

In `/home/rpmessner/dev/utils/skills`, ran `python3 skills/dispatch/scripts/go-state.py` and `python3 ../docketqueries/skills/dispatch/scripts/go-state.py` consecutively. Both exit 0, identical JSON: `{"go_outside_queue":[],"board":"work","needs_attention":[],"unreported":[],"stale_holds":[],"finished_epics":[]}`. No observed differences.

Docket `skipped` is observation notes, not stopped builds; `skipped_builds` maps to script `skipped`. Empty skipped/design keys remain omitted. `unreported: null` with reason means unknown (exit 1), not empty. Docket checks an owner hold beside an open pull with confirmed absence of a build terminal directly, unlike legacy reliance on `in_review` which an owner step can mask. Docket ages only rescope, retains inconclusive targets and counts open descendants. Parked/unavailable history can now yield explicit unknown. The board scalar does not replace hidden-mark exit 3.

## Review against e337c7ae2c4b463058fd0de240d56720af58ec19

1. Standards: shared query decoding, no dependency or lifecycle changes. Retained Python rules only behind compatibility branches. No open Critical/Important findings.
2. Spec: addressed duplicate singleton fixture incompatibility above. No changes to `check_captures`, `check_publish`, documents or body parser. `check-body` remains sk-kle. No open in-scope findings.
3. Risk: malformed JSON and command errors refuse; duplicate keys rejected. Approval is still separate from checkout discovery. Locks, identity and liveness checks retained. Queries are observations, not atomic across separate commands. No new persistence. No open Critical/Important findings.

Docket does not supply the full selected image records in verify-design, configured repo inventory in guard paths, or proof of parking via loop state. Publication still reads the question, config readers still parse repos, and dispatch still checks live Herdr, Git and gh targets. No further in-scope work identified.

## Final gates

- `nice -n 19 python3 scripts/check.py` and `nice -n 19 uv run --python 3.9 --no-project python scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors each.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 284 tests in 122.289s, OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 284 tests in 107.716s, OK. Both include isolated symlink startup.
- `git diff --check e337c7ae2c4b463058fd0de240d56720af58ec19...HEAD`: clean. Main `docket check`: valid, errors [], legacy_skipped 28.
