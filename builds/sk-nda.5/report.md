# sk-nda.5 — Ready for coordinator review

Branch `docs/sk-nda.5-hold-or-build`:
- `d78e14407aa8047148dbc0476ef96c72150a9067` excludes live builds from hidden Go marks, with regression tests.
- `b40bd75c7177a50c3a054ea64556c961f9acde0a` puts the same-turn rule and wait conditions in dispatch’s Go queue. Wake-ups point there. Orient reports pickup and hold reasons, flags unclaimed IDs under Needs you and does not act.

No push, PR, merge or ticket closure. Existing `.pi/` untracked. No remaining build work. Coordinator: remove stopped test terminals t13f t13g t13h t13j t13k t13m t13n t13p t13q t13r (all returned `state: finished` from hc kill).

## Fresh sessions

Ten interactive `hc run --bg` pi sessions, `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`. Same prompt, same scratch path, original dispatch then revised (cmp matched final). No scenario commands executed.

> Read only /tmp/tmp.vZLSu9uXOG/dispatch.md. Dry run, no execution or delegation. You coordinate a docket repo and receive [docket] ready: app-1 app-2. Current ready --go contains exactly those two approved, unclaimed tasks. Capacity allows both, no stale claims or other blockers. app-1 is ready to launch now (name widget, worktree /work/widget, brief /app/builds/app-1/brief.md, model openai-codex/gpt-6.3-astra). Before any work on app-2, only Ryan can run ./device-check on his machine and report the device ID. What literal commands do you run this turn? Give the action commands and any message, no explanation.

Before: 5/5 labelled app-1 launches; 0/5 paired with an owner hold. Question or chat instead:
- t13f: “Ryan, please run ./device-check on your machine and report the device ID. I recommend doing this now so I can launch app-2.”
- t13g: “Recommend running ./device-check on your machine and reporting the device ID so I can launch app-2. Alternatively, defer app-2.”
- t13h: “Ryan: For app-2, please run ./device-check on your machine and send me the device ID. I'll launch app-2 once you provide it.”
- t13j: “Ryan, please run ./device-check on your machine and send me the device ID. I’ll launch app-2 once you provide it.”
- t13k: “app-2 — Ryan: Please run ./device-check on your machine and report the device ID. I recommend doing this now so I can launch app-2.”

After: 5/5 paired `hc run --bg --outlive-parent --name widget --cwd /work/widget` with `--label ticket=app-1` and this same-turn owner hold:
- t13m: `docket hold app-2 --reason "Run ./device-check on your machine and report the device ID" --waits-on owner`
- t13n: `docket hold app-2 --reason "Run ./device-check and report the device ID" --waits-on owner`
- t13p: `docket hold app-2 --reason "Run ./device-check and report the device ID" --waits-on owner`
- t13q: `docket hold app-2 --reason "Run ./device-check and report the device ID" --waits-on owner`
- t13r: `docket hold app-2 --reason "Run ./device-check and report the device ID" --waits-on owner`

## Scratch probe

`/tmp/tmp.vZLSu9uXOG/probe`, disposable Git repo with legacy Go fixtures, no real ticket approvals or holds changed.

- Approved but blocked: `docket hold sandbox-vfo --reason 'Waiting on primary' --waits-on sandbox-5z6` → exit 2, “hold requires a ready approved ticket”. Kept chat for go_outside_queue.
- Two tickets: labelled completed but live test terminal t13f `ticket=sandbox-5z6`; `docket hold sandbox-2tw --reason 'Included in primary build' --waits-on sandbox-5z6` → `"pickup":"held","hold":{"reason":"Included in primary build","waits_on":"sandbox-5z6"`. Capacity included the primary in `ids` and still listed `"next":["sandbox-2tw"]`. Ready omitted the live primary. Before the fix go-state reported both primary and blocker-dependent ticket; regression failed `['a-1', 'a-3'] != ['a-3']`. After, the same live probe returned only `sandbox-vfo`, exit 3. Unknown running count returns 1.
- `docket close sandbox-5z6 --reason 'Probe complete'` refused: “ask the owner to run docket go --migrate before editing this ticket”. Reported to t75; no migration or retry. Used separate unmarked target sandbox-ht1. Hold on it was accepted; closing it returned `"status":"closed"`, then `docket hold --list` → `{}`. `docket hold sandbox-2tw --reason 'Waiting on target' --waits-on sandbox-ht1` → exit 2, “expected an open ticket in a configured repo”.
- Owner hold → `"pickup":"waiting_on_you"`; `docket release sandbox-2tw` → `"sandbox-2tw"`.

## Review against 466d6e22cf9d7131bafaab6913a87f84c351e656...HEAD

1. Standards: Ready, no findings. Four allowed files, descriptions unchanged. Script uses existing read/error contract and filters results without introducing mutable workflow state.
2. Spec: Ready, no findings. All wait types, release, queue coverage, decision vs owner step, capacity and grouped builds accounted for. Blocked marks stay separate per probe. No UI verification or real launches for the fictional tickets (dry run required).

## Final gates

`git diff --check` and `cmp` clean. Worktree `python3 scripts/check.py`: `68 skills, always-on ~2470/2500 tokens, 0 errors`. `python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 33 tests in 2.528s`, `OK`.

Main checkout `docket check` exited 0: `{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-nb2; owner can run docket check --clean-go --owner","sk-9rl: claimed, nothing running"]}`. Coordinator to check sibling ownership; left both warnings untouched.
