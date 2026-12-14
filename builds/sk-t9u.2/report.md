# sk-t9u.2 — launch command

Build criteria met. Ticket acceptance still needs the coordinator to launch one real build. No real pi build started here. No push, PR or ticket close.

Branch `feat/sk-t9u.2-launch-command` in `/home/rpmessner/dev/utils/skills-launch`: `fb842cf` (prepare/start, template, docs, CLI tests), `289786e` (review fixes). Only the pre-existing untracked `.pi/` remains outside git.

`skills/dispatch/scripts/launch.py prepare` writes the brief and loop record; `start` checks ownership, blanks and capacity, records its attempt before hc run, checks native startup and holds carried tickets on confirmation. The skill points to `brief-template.md` for Standing rules and the default model. Per t75 the old Billing value `openai-codex/gpt-6-astra` was stale: the template names `openai-codex/gpt-6.3-astra`. The existing try-it test still checks every handoff field, now in the template (scope extension approved by t75).

## Try it

From the build checkout run `python3 -m unittest -v skills.dispatch.scripts.test_launch`. Expect 25 passing CLI cases in temporary Git repos, with no real terminals. For the next approved build, from its docket main checkout in the coordinator terminal, set `D=/home/rpmessner/dev/utils/skills-launch/skills/dispatch/scripts` and substitute the actual ID, name and feature branch:

```bash
python3 "$D/launch.py" prepare "$id" --name "$name" --branch "$branch"
python3 "$D/launch.py" start "$id"
```

Expect an absolute brief path followed by exit 2 asking to fill slots. Edit that file, then repeat only `start` when the ticket is in capacity `next`. Expect a terminal address and exit 0 after native confirmation. Exit 1: inspect loop and hc get; never relaunch blindly.

## Evidence

Saw failures before implementing the preparation, refusal, launch, startup and review cases. Real scratch repo `/tmp/tmp.jJh3HxWs81/repo`, real docket documents and hc; per t75, fixture only for `docket capacity --json` and `sleep 300` substituted for the pi argv in a one-off Python harness. No Go changes. `prepare` printed `/tmp/tmp.jJh3HxWs81/repo/builds/launchprobe-uf8/brief.md`. Filled slots, `start` printed `t15h`, recorded `Startup: state=live status=None turn=0` and exited 1 after 60.03s as expected. The later review commit turns the last fractional wait timeout into a startup diagnostic rather than printing the subprocess timeout. No repeat of the one allowed live check.

`hc get t15h --json` excerpt:

```json
{"address":"t15h","argv":["env","DEVSERVE_OWNER=launchprobe-uf8","sleep","300"],"cwd":"/tmp/tmp.jJh3HxWs81/launchprobe-uf8","die_with_parent":false,"labels":{"herdr.space":"launchprobe-uf8","ticket":"launchprobe-uf8","where":"launchprobe-uf8 / 1"},"name":"launchprobe-uf8","parent":"t14v","state":"live","status":null,"turn":0}
```

`hc kill t15h` returned `state: finished`, `reason: killed`. Coordinator removal: **t15h** only.

## Review against 9a33fcf3f44a0cd567e3c0d84ff65de962808dd4

- Standards: Important, `launch.py:confirm` originally interpreted status inline. Declared startup transitions and pure step in the second commit. Template extraction broke `test_try_it_brief.py` at the old fence; fixed with approval.
- Spec: Important, `prepare` refused a new explicit worktree path and could miss a remote default when origin/HEAD was uncached. Fixed and exercised both. Malformed capacity and empty run address now fail closed. Real pi delivery remains for coordinator acceptance, not judged from sleep.
- Risk: Important, newline injection in loop fields and hard-linked loop writes; added failing CLI probes then rejected both. No deletion or movement of main files. Exclusive creation, loop lock and durable attempt marker protect existing docs and prevent a second start after failure. Capacity is a snapshot, not a reservation: keep launches sequential. No open Critical/Important findings. Ready for coordinator verification.

## Guard refusal

```
python3 -m unittest skills/dispatch/scripts/test_launch.py; scratch=$(mktemp -d); echo "$scratch"; git init -qb main "$scratch/repo" && cd "$scratch/repo" && docket init --prefix launchprobe && docket new 'Sleep stand-in' && git add docket.toml tickets && git commit -qm scratch && docket check
BLOCKED: The commit's target directory could not be determined from the command. Run the commit as a separate command with a literal path.
```

Reported to t75 and followed the guard's prescribed separate literal-path command with approval.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 58 tests in 9.172s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors (unchanged).
- `docket check` in `/home/rpmessner/dev/utils/skills`: `{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-8d0; owner can run docket check --clean-go --owner","stale go mark on closed ticket sk-9ro.5; owner can run docket check --clean-go --owner"]}`. Both warnings present before the change.
- `git diff --check`: clean.
