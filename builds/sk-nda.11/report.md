# sk-nda.11 — ready for owner verification

Commit `94ecd8bce1bd5a97f1b4e2b1d13c81a60482bd58` on `fix/sk-nda.11-join-caller-space`. Only `skills/dispatch/scripts/coordinator-start` and `test_coordinator_start.py` changed. No push. Pre-existing untracked `.pi/` untouched.

A hand-made space has an ID distinct from its displayed title. The old launcher always used the repo name as the ID, creating a second space. The launcher now reads the existing `herdr-app ls` check before launch and uses the matching space ID only when the caller terminal itself is in that space and its title matches the main checkout name. No tab label: Herdr adds a new tab. At inspection time the original two dotfiles spaces were no longer both present: only `["dotfiles","dotfiles",["t16s","t16v"]]` remained. No owner terminals changed.

## Live probe and launcher verification

From the build worktree, the exact listing command used before and after each run was:

```sh
herdr-app ls | jq -c '.spaces[]|select(.name=="sk-nda11-probe")|[.id,.name,[.tabs[]|[.name,.terminals[].terminal]]]'
```

```sh
git init -q sk-nda11-probe && herdr-app do space.new --name sk-nda11-probe --folder "$PWD" --argv '["sleep","900"]' --focus false
# before: ["spaa7357dbee24b962f16eac7ab8afc774","sk-nda11-probe",[["1","t171"]]]
hc get t171 | jq '.labels'
hc run --bg --label herdr.space=spaa7357dbee24b962f16eac7ab8afc774 -- sleep 900
# after: ["spaa7357dbee24b962f16eac7ab8afc774","sk-nda11-probe",[["1","t171"],["2","t172"]]]
hc get t172 | jq '.labels'
hc kill t172
```

`where` was `sk-nda11-probe / 1` then `/ 2` for the second terminal; the latter had no `herdr.tab`. For the actual launcher I supplied the scratch caller ID and replaced only COMMAND in memory, never launching Claude or moving focus:

```sh
# before: ["spaa7357dbee24b962f16eac7ab8afc774","sk-nda11-probe",[["1","t171"]]]
HC_TERMINAL_ID=t171 python3 - <<'PY'
import runpy, sys
script = 'skills/dispatch/scripts/coordinator-start'
main = runpy.run_path(script)['main']
main.__globals__['COMMAND'] = ['sleep', '900']
sys.argv = [script, 'sk-nda11-probe']
main()
PY
# sk-nda11-probe: started at t17b
# after: ["spaa7357dbee24b962f16eac7ab8afc774","sk-nda11-probe",[["1","t171"],["2","t17b"]]]
hc get t17b | jq '{argv,labels,state}'
hc kill t17b
hc kill t171
herdr-app ls | jq '[.spaces[]|select(.name=="sk-nda11-probe")]'
# []
```

`t17b` was live with argv `["sleep","900"]`, role coordinator and the same space ID. Scratch repo deleted. Finished records for coordinator removal: **t171, t172, t17b**.

## Standards

Against `33ae0370a9589dae2c6aa31621ffa1df7d094425...HEAD`: Ready, no findings. Stateless layout lookup, no new lifecycle. Comment explains Herdr's ID/title distinction. Nothing declined.

## Spec

Ready, no findings. Duplicate titles in the fake layout force selection by caller. Different title and absent caller keep the repo label; reuse still checks role and cwd and focuses the existing address. Owner acceptance remains external to this build.

## Risk

Ready, no confirmed breakage. Level 5 proof above: Herdr accepts the actual space ID without a tab label. Window unavailable still permits background launch. Layout is a snapshot (launcher lines 86–95); concurrent renaming/closing between lookup and run isn't atomic. No new persistence or config. Declined to exercise a real Claude session per brief. Cheapest regression check is the focused suite below. Zero findings across all axes.

## Gates

- `python3 -m unittest discover -s skills/dispatch/scripts -p test_coordinator_start.py`: red first, 1 failure of 9 (`herdr.space=demo` instead of `herdr.space=sp3`); green 9/9 after fix.
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 113 tests in 18.533s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors.
- `docket check` in main: valid true, errors []; stale go warnings on closed sk-8d0 and sk-9ro.5. `git diff --check` clean.

## Try it

Owner only: in a hand-made Herdr space titled exactly like a main checkout with no live coordinator, cd to that repo and run `/home/rpmessner/dev/utils/skills-joinspace/skills/dispatch/scripts/coordinator-start --focus .`. Expect the coordinator in a focused new tab beside the shell, one space with that title. Please confirm before ticket close. CLI only; no browser, preview, database or recording applies.
