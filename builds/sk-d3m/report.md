# sk-d3m — coordinator startup and docket wake-ups

Branch `feat/sk-d3m-coordinator-start`, base `8706bd536628df1b4098380d92c62c229132455d`. Build checks passed. Owner launch and fresh-session acceptance remain open; do not close on this report alone.

- `a3d66b6e0425d4455734c1c414d41843b0824a92` unchanged sk-nda.3 ticket carry per t75 for the hook.
- `a333c2dbf53ab81ef91559d5acd13b0b6cdd23e5` executable `skills/dispatch/scripts/coordinator-start` and seven CLI tests.
- `7582282e67f52ee26f0cb0d81d28996338dca45e` dispatch pointer and wake-up table. Orient already requires this section. No install, config edits, publication or ticket closure. Pre-existing untracked `.pi/` untouched.

## Try it

From a trusted real docket repo with no existing coordinator and an available hc-compatible name, run:

```sh
~/dev/utils/skills-coordstart/skills/dispatch/scripts/coordinator-start --focus .
~/dev/utils/skills-coordstart/skills/dispatch/scripts/coordinator-start .
```

Expect `started at t…`, a focused repo-named Herdr space with Claude Code, then `already running at` the same address. Without `--focus` the first launch stays in the background. Claude should orient, act on pre-existing Go work within capacity and report without waiting for a handoff or another prompt. This can start real builds. Check `hc ls --label role=coordinator --json` and the session's report. If the window is unavailable, expect a background notice instead.

After approval and integration into the main checkout, install with:

```sh
ln -s /home/rpmessner/dev/utils/skills/skills/dispatch/scripts/coordinator-start ~/.local/bin/coordinator-start
```

## Evidence

Change to default (2) implementation approved by t75: `space.new --name ... --tab ...` gave `hc get` name null, with a shell that stays live after the program. Instead `hc run --bg --outlive-parent --name <repo> --label role=coordinator --label herdr.space=<repo>` creates both named resources, with or without a window. `herdr-app` checks window availability and focuses on reuse or request. An immediate focus probe returned `no running terminal` before adoption; bounded retry for that response fixed it. Real `--focus` check on t12g asserted active space and passed.

Ran the script's `main()` via Python runpy, substituting only `COMMAND=['sleep','300']` in memory in a scratch git repo. Real `hc get probe-d3m --json` immediately after `probe-d3m: started at t12f`:

```json
{"address":"t12f","argv":["sleep","300"],"cols":200,"created_ms":1797203897378,"cwd":"/tmp/sk-d3m-riPqPiWI/probe-d3m","die_with_parent":false,"exit_code":null,"finished_ms":null,"identity":"ghostty 1.3.2-dev","keep":false,"labels":{"herdr.space":"probe-d3m","role":"coordinator"},"name":"probe-d3m","notify":true,"parent":"t123","pid":3908577,"reason":null,"reported":false,"rm":false,"rows":120,"screen":"exact","signal":null,"state":"live","status":null,"status_ms":null,"template":null,"title":"","turn":0}
```

`herdr-app ls`: probe-d3m inactive, t12f. Second invocation naming its linked checkout: `probe-d3m: already running at t12f`; only t12f matched, space now active. Removed all scratch terminals and spaces; final `hc ls --all` and `herdr-app ls` empty-match assertions both returned true.

TDD: `python3 -m unittest skills/dispatch/scripts/test_coordinator_start.py` initially failed on success for unreadable core, missing t4 reuse, missing t9 launch, unsupported --focus, absent background notice, failed reuse without window and empty cwd accepted. Green: 7 tests OK. Real git; fake hc and herdr-app only. Literal wake lookup against base vs HEAD (multi-ID ready, answered, reopened, merged) changed `[False, False, False, True]` to `[True, True, True, True]`; both question rows point to question show. This checks retrieval, not agent behavior.

## Standards

No open code findings. Reviewed base...HEAD in-session. One-shot shell adapter, standard library, existing skill and no new always-on description. No independent agent reviews per brief.

## Spec

No known missing build deliverable. **Outstanding acceptance**: owner to try real Claude startup with pre-marked work; coordinator to arrange fresh-session checks for each table row (including declined approval and reopened questions). Zero fresh-agent reps here: brief forbids starting agents. No claim about live Claude trust/auth or actual queue actions.

## Risk

Fixed focus/adoption race above. Safety fact (real app): a labelled main checkout is reused even when called from a linked worktree. Unknown core state fails closed in tests. `coordinator-start` passes the basename directly to `hc run --name`; hc requires a unique live name, 1–32 lowercase letters, digits, `_` or `-`. A conflicting or invalid name may block launch rather than rename another terminal. App-down case tested with stubs only; did not shut down Herdr. No Critical/Important implementation findings open. Re-run the tests and owner/fresh-session checks before acceptance.

## Final gate

```text
git diff --check 8706bd536628df1b4098380d92c62c229132455d...HEAD: exit 0
python3 -m unittest discover -s skills/dispatch/scripts
.................................
Ran 33 tests in 2.531s
OK
python3 scripts/check.py
68 skills, always-on ~2468/2500 tokens, 0 errors
docket check (main checkout)
{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-nb2; owner can run docket check --clean-go --owner"]}
```
