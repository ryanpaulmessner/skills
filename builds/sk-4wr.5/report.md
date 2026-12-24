# sk-4wr.5 — instruction inbox and stop guard

Branch `feat/sk-4wr.5-instructions` in `~/dev/utils/instructions`, base `16e5bd69290f576c9dddfe93195929a92f6220df`.

- `dfd25f29f9e1d51c398b4d5d92395450870e8b82` — notes, receipts, reconciliation, stop handler, submission guards, command reference and tests.
- `6e880645e93fe1aeb050b74c129f73026a8d59bd` — defer loop creation on invalid transitions, tighten identity/readback checks, test stale rounds.

No push, PR, ticket edits or real interrupts. No child terminals started or left for removal. Only pre-existing untracked `.pi/` remains. No browser or UI change.

## Behavior and model mapping

`skills/dispatch/scripts/instruct.py` uses `handoff_model.step`, not a second transition table. The state-machine-skeleton principle kept the effects behind model decisions. Ticket notes supply the inbox; `- Instruction: <id> <status> <evidence>` lines in the loop supply the latest observation. `go-state.py` reads the same pending scan first, including held and active tickets. The board and exit code still describe the Go queue.

| Runtime | Model row / effect |
| --- | --- |
| `new [--stop]` | New/save → Pending/notify after write and readback. One send, outside the lock. A lost wake changes no state. `seen` is an acknowledgement within Pending, not another model phase. |
| `pending`, `status`, `go-state.py` | Read only; no implicit claim or attempt. Coordinator follows the same handling instructions on a scan as on a wake. |
| `outcome acting`, `stop` | Pending/wake or Pending/reconcile → Acting/attempt. Persist and fsync the attempt before interrupt. Duplicate stop on Done or Paused stutters. |
| Stop guard | `*/stop` sets stopped on the dispatch operation; Acting/submit then yields Paused/no action instead of dispatch. Launch/run, round/send, publish push and PR create/edit, and install re-read under the same checkout lock as note creation and stop. Gates do not hold it; push/PR/install release it after process submission. An already submitted operation may finish. |
| `stop` verified target | Acting/submit → action: interrupt only the current round's exact live address with the matching ticket label and worktree. Read native status, hold for owner, then Acting/verify → Done/evidence for finished, idle or done. Keep the tree. |
| `outcome done` | Ordinary actions are external: the coordinator attests submission and verification together with evidence; the command evaluates Acting/submit then Acting/verify. This CLI cannot itself observe arbitrary external submissions. It does not implement or authorize GitHub merges or change approval checks. |
| `outcome paused`, uncertain stop, stale stop attempt | Acting/crash → Paused. On the next exclusive stop invocation, an abandoned Acting receipt pauses rather than replaying an interrupt. Ordinary work requires the coordinator to record a crash as paused; scans cannot distinguish a running external attempt from a crashed one. |
| `outcome seen` or `done` from Paused | Paused/reconcile → Pending/lookup or Done/lookup+evidence. Requires `--evidence 'lookup …'` attesting absence or verified completion, respectively. No automatic retry. The coordinator must actually perform that lookup. |

A stop remains binding even when done. **Resume** requires a later ordinary note on that ticket, with its done receipt after the stop's done receipt. Every stop must be covered. No keyword parsing: any such ordinary completion counts, so the coordinator instructions reserve it for explicit resume. This does not release a Docket hold or waive Go, design, capacity or approval checks.

## Review against base

- **Standards:** `instruct.py:230,261` uses model outputs for attempts, submission, crash and verification. Tightened stop receipt writes to use the returned phase. Python 3.9, stdlib, isolated imports, no description change; SKILL.md 8,262 bytes. No open standards blockers.
- **Spec:** native `hc get` reports `status.state`, unlike the flat list status. Corrected and tested with a nested fake. Added replacement-round and uncertain-attempt tests. Chat only records and wakes. Command references updated in chat.md and one line of SKILL.md. No additional daemon, timer or merge workflow.
- **Risk:** `instruct.py:70,196` and `launch.py` — an illegal initial outcome could create a stub that broke prepare. Reproduced, then deferred file creation and tested. Real scratch Docket accepted a note, missed wake, pending scan, acting and done; it rejects `doc show loop` before build metadata exists (missing Build name), but lists the receipt as an unknown line without losing build state once fields exist. Prepare preserves pre-build receipts and legacy Go scanning skips receipt-only files. `closeout.py:445`: a gate wrote a stop into the fake ticket, the subsequent push refused, the remote had no build branch, and publish succeeded after resume. No open Critical or Important findings within the brief.

## Verification

Focused CLI tests failed before implementation and passed after. Real Docket probe used temporary HOME/XDG directories, scratch Git checkout and disabled hc. No live dispatch effects tested.

Final gates, serial, nice 19:

- `python3 scripts/check.py` and `uv run --python 3.9 --no-project python scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors` each.
- `python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 353 tests in 152.934s` / `OK`.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 353 tests in 137.666s` / `OK`.
- `git diff --check 16e5bd69290f576c9dddfe93195929a92f6220df...HEAD`: clean. Main-checkout `docket check`: valid, no errors, 28 legacy skipped; warnings sk-3ww and sk-7gq claimed, nothing running. Commit hook warned sk-g3x has no Go; no tracker changes made.

## Limits and remaining work

No timer or independent stop worker per brief. A coordinator with no wake-ups at all will not see an instruction until its next wake or turn-end scan. A timer would bound missed-wake detection for an available coordinator; it would not preempt a blocked coordinator. During a gate the saved stop itself prevents a later submission even if the coordinator has not yet run `stop`. Actual interrupt and hold wait for the handler. Failed/uncertain native confirmation stays paused for lookup. Direct commands outside these guarded entry points are not intercepted. Publication and live pair trial remain with the coordinator.
