# sk-hvo — ready for coordinator verification

`chore/sk-hvo-trim-go-state`, reviewed against `8706bd536628df1b4098380d92c62c229132455d`:
- `47321b701a8c2fb1ebe0564df1cad6df3c4b437e` carry sk-nda.3 unchanged per t75
- `7212284b95fb4b33879b945393919645b2ca2068` use docket for stale claims

Initial commit hook failure:

```json
{"valid":false,"errors":[{"file":".git/docket/go/sk-nda.3","reason":"unknown go ticket in this checkout"}]}
```

Resolved per t75 by copying the missing ticket from main (`cmp` identical) in its own commit. Both hooks passed without bypass. No marks changed.

## Changed

`skills/dispatch/scripts/go-state.py` reports only `go_outside_queue`; no Herdr calls. `test_go_state.py` covers the CLI without hc, including failed queue reads. `skills/{dispatch,orient}/SKILL.md` replace the obsolete script field with docket's ready flag and check warning. Dispatch verifies ownership and resets stale claims itself; orient reports them without asking Ryan to edit.

## Installed docket probes

(a) Scratch Git repo `/tmp/sk-hvo.6eNur5`, `docket init --prefix probe`, unmarked in-progress control plus `git archive 7078e60 tickets/sk-9ro{,.1,.2,.3}.md` with the original owner mark intact and only the archived .3 status changed for replay. `hc ls --label ticket=sk-9ro.3 --json` → `{"hidden_finished":0,"terminals":[]}`. Output (ticket fields projected):

```
docket ready --go --json
[{"id":"sk-9ro.3","status":"in_progress","go":{"by":"owner","at":"2026-12-13T21:47:13.398252485Z"},"stale_claim":true}]
docket check
{"valid":true,"errors":[],"warnings":["probe-u9d: claimed, nothing running","sk-9ro.3: claimed, nothing running"]}
```

The unmarked control also had `stale_claim: true` in plain ready. Script exit 0, `{"go_outside_queue":[]}`. Scratch `docket update` refused to edit the legacy ticket before owner migration, so the scratch fixture status was changed directly, not the mark. This migration prerequisite may affect real status resets; coordinator notified.

(b) Main `ls .git/docket/go` included `sk-hvo`, not `sk-9ro.3`; only `.3` had a `go:` line. Main `docket ls --json` (selected fields):

```
{"id":"sk-hvo","go":{"by":"owner","at":"2026-12-13T23:09:43.412985533Z"}}
{"id":"sk-9ro.3","go":{"by":"owner","at":"2026-12-13T21:47:13.398252485Z"}}
```

(c) Main `docket ready --go --json` IDs: `["sk-d3m","sk-nda.1","sk-9rl","sk-nb2","sk-0x2","sk-eqk"]`. Absent: `.3` blocked by `.5` (`.1` and `.2` closed). Scratch `.3` deferred: ready --go `[]`, script exit 3 with `status: deferred`. Main cwd, `python3 ../skills-gostate/skills/dispatch/scripts/go-state.py` exit 3:

```json
{"go_outside_queue":[{"id":"sk-9ro.3","title":"Build sessions use devserve for browser checks","go":true,"status":"open","blocked_by":["sk-9ro.1","sk-9ro.2","sk-9ro.5"]}]}
```

## Standards

Diff against the requested base: no findings. Stateless filtering, no mark parsing or new dependencies. No items declined.

## Spec

No findings. All three probes support removal. Only the four requested paths plus the approved ticket copy changed. No fresh-agent wording reps (no delegation); checked the revised instructions against the observed outputs.

## Risk

No shared config or hooks changed. Removed JSON key has no remaining consumers under skills. Real replay asserted the exact stale flag and warning (level 5); rerun (a) before deploying on older docket versions. Inherited marks remain outside the direct-mark script's scope. No outstanding code findings on any axis. Remaining: coordinator verification, publication and ticket close.

## Verification

Red: old script exited 1 without `hc` instead of 0. Green: focused 3/3. Final runs:

```
python3 -m unittest discover -s skills/dispatch/scripts
Ran 24 tests in 1.913s
OK
python3 scripts/check.py
68 skills, always-on ~2468/2500 tokens, 0 errors
docket check (main)
{"valid":true,"errors":[]}
git diff --check 8706bd536628df1b4098380d92c62c229132455d...HEAD: exit 0
```
