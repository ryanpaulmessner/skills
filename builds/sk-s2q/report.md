# sk-s2q — coordinator recovery

Closing either the coordinator's pane or its own space reproduced 129/killed. Closing the launching shell's space did not end its outliving child in another space. The incident records cannot say which action occurred or who took it. The owner’s Start button path remains an owner check, not a proven cause.

Branch feat/sk-s2q-coordinator-resume, base d26b55144ee6431b7037e59614720e2fd62d37b7. Commits 985cb55228292d87b09b0cafd48684e4501bffb4 and d440c4687be9c33522ca1734dbfb5b83f65838e5. Only preexisting untracked .pi/ remains. No publication or ticket closure.

## Probe

Scratch spaces only, focus false. `hc get --json` after each action (state / exit / reason / signal). No scratch program advertised an OSC resume command. `keep:true` is not evidence of a retained command. Neither hc ls nor get exposes one; hc keep is for live terminals and explicit kills are final. The guide documents preservation on signal loss, not a manual resume API for these finished terminals.

- `pane.close` on t1br (Python HUP handler exits 129): finished / 129 / killed / null. Repeated on t1c3 with the launcher: same result.
- `pane.close` on the only launcher pane required confirmation; confirmed `space.close`: shell t1bs finished / 1 / killed / null; t1bt in another space live / null / null / null, parent t1bs, die_with_parent false.
- `space.close` containing t1bv (same handler): finished / 129 / killed / null. Plain sleep t1bt finished / null / killed / 1, shell t1bq finished / 1 / killed / null. Repeat cleanup: t1c4 finished / null / killed / 1; shell t1c2 finished / 1 / killed / null.
- Normal exit t1bw (`true`): finished / 0 / exited / null, retained `session` UUID label. All nine scratch terminals finished; removal left to coordinator. Scratch spaces closed. No core/window restart, no Claude session started or resumed.
- t17q and t1bh: both finished / 129 / killed / null; keep true, die_with_parent false, finished_ms 1797220336406 and 1797220321978. Both complete final footers and matching project JSONL files exist. Filtered footer lines only:
  - t17q: `claude --resume 03da4f7c-b30a-443b-901d-7ec82c69d516`
  - t1bh: `claude --resume f88d7438-7193-4528-a16b-9a1f6c01035c`

## Changes and evidence

`skills/dispatch/scripts/coordinator-start` reuses live coordinators first. Otherwise compares matching finished records by get.finished_ms; a newer normal exit supersedes an older hang-up. Reports local time and cause, resumes by UUID or explains a fresh start. `--fresh` skips recovery. `--focus --expect` remains live-only. Updated its CLI tests, `skills/orient/SKILL.md` and `skills/dispatch/recovery.md`.

Both local and core help list `--session-id <uuid> Use a specific session ID for the conversation (must be a valid UUID)`. Fresh starts probe `hc exec -- claude --session-id <uuid> --help`; rejected/unsupported probes preserve the original unlabelled launch. No retry after a background launch (could duplicate a session). The UUID label survives resume. Only unlabelled terminals use the exact final footer plus a checkout-specific file check; no shell evaluation.

Scratch integration: ran launcher via runpy with real hc and app, substituting harmless Python at the hc run boundary and pinning the space to the scratch ID. Initial attempt naming repo after the space ID exceeded hc's 32-character name limit; retried using sk-s2q-check. After closing t1c3's pane: `sk-s2q-check: last coordinator t1c3 ended by hang-up at 2026-12-13T23:17:29-05:00`, `sk-s2q-check: resumed t1c3 at t1c4`. Verified same name, role, space, session label and `--resume 218dc772-786f-4d24-9ba9-ed7a8ff1a2b8` in t1c4 argv and output. This checks transport, not Claude conversation restoration.

## Standards

Ready. No open findings. One-shot lookup and launch, no new persistent state outside hc labels. No unrelated changes. Agent instructions reviewed against incident records; no independent agent reps (brief prohibits children).

## Spec

Ready. CLI red run: 9 failures, 1 error before implementation; original focus/reuse tests retained. New tests cover notice, newest exit, labels/placement, legacy fallback, termination, fresh, live precedence and help rejection. No missing implementation found. Declined to judge docket UI: its coordinator owns unexpected-end visibility and approval routing.

## Risk

Important fixed: `existing` originally resolved empty finished cwd to the caller’s checkout; regression test reproduced `demo: resumed t4 at t9` instead of fresh. d440c46 requires an absolute path; gate green. Strict UUID argv and footer/file tests reject trailing commands and unrelated text. No open Critical/Important findings. Existing concurrent start race remains; hc run acknowledgment does not guarantee Claude can load a labelled conversation. Project path encoding verified for both incident paths, not unusual long paths. No real Claude or owner-window test.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 145 tests in 33.282s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `git diff --check`: clean. Main checkout `docket check`: valid true, errors [], legacy_skipped 28, existing stale go warnings sk-8d0 and sk-9ro.5.

## Try it

Owner only, after installing the branch: choose a disposable repo with no approved work. Start it from docket, leave a distinctive message in Claude, close only that coordinator pane, then run `coordinator-start <repo-path>`. Expect a timed hang-up notice, `resumed <old> at <new>` and the same conversation. Repeat while live to focus the same address. Close again and use `coordinator-start --fresh <repo-path>` for a new conversation. Docket's Start button can also be checked for the same recovery; its own display of the notice is separate work. No browser preview, database, walkthrough or video applies.

## Fix round 1

Important finding fixed in `06eb14c`: resume previously left the coordinator idle at a new address. `RESUME_PROMPT` now follows the UUID as one final argv element. It explains the interruption, directs the coordinator to read `$HC_TERMINAL_ID`, follow dispatch/recovery.md, recheck the go queue and go-state.py, locate its builds and send each live owned build the new address before continuing. Fresh launches and `--fresh` keep the original prompt.

Both `claude --help` and `hc exec -- claude --help` show `Usage: claude [options] [command] [prompt]` and `-r, --resume [value]`. CLI tests failed first in five resume cases. Final gates: 145 dispatch tests passed in 32.522s; scripts/check.py 68 skills, ~2469/2500 tokens, 0 errors; git diff --check clean; main docket check valid, no errors, 28 legacy skipped and the same two stale go warnings. No real Claude sessions launched. Owner check: the resumed coordinator should start recovery on its own and re-announce its address to surviving builds.
