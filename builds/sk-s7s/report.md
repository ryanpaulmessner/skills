# Build report: sk-s7s

## What changed

- `skills/dispatch/scripts/launch.py` gives new Pi and agy terminals the same GitHub credential-free environment. It unsets GitHub token variables and the SSH agent socket, gives `gh` a fresh empty config directory, and disables Git's SSH identities, HTTPS credential helpers, and credential prompts. Local Git configuration still supplies commit identity. The launch wrapper applies to start, restart, and resume. It does not change an already-running terminal or the coordinator's environment.
- `skills/dispatch/scripts/closeout.py gate` reads the base from the main checkout's local tracking ref and records `base_source: local_tracking_ref`. Coordinator publish still checks origin and merges a moved base as before. This change was authorized after the credentialless terminal exposed the old gate's network read.
- No hooks, fetch paths, or existing worker instructions changed. `launch.py worker` had not merged into the base. The launch guide now names the coordinator as the owner of authenticated GitHub reads and publication.

## Evidence

The test-first launch check failed because the old argv passed all five seeded token and agent variables through. The test-first closeout check failed because `git ls-remote --symref origin HEAD` hit an unreachable remote. After the changes, all five focused launch tests and all six focused closeout tests passed. The closeout tests include reuse of a gate receipt followed by a base move during publication.

Scratch Herdr terminal `t35g` ran the actual build launch wrapper with a probe instead of an agent. It printed:

```text
You are not logged into any GitHub hosts. To log in, run: gh auth login
gh auth status exit: 1
git@github.com: Permission denied (publickey).
fatal: Could not read from remote repository.
SSH origin read exit: 128
fatal: could not read Username for 'https://github.com': terminal prompts disabled
HTTPS credential fill exit: 128
178f10dbea0a016088b58b4fd1da929d0f98ab14 refs/remotes/origin/main
[main 2ff6bb6] Verify local commit without GitHub credentials
local commit exit: 0
68 skills, always-on 16438 chars = ~4109/4200 tokens (old measure 2469), 0 errors
manifest gate exit: 0
```

The coordinator's shell ran the same `git ls-remote --heads origin feat/sk-s7s-no-gh-creds` from the same worktree and got exit 0. The unchanged push guard refused a dry-run push in the coordinator shell, so the coordinator approved paired SSH reads as the substitute. No push was attempted over the network; remote write permission itself was not tested.

Before the closeout fix, scratch terminal `t35j` failed to record even the manifest gate:

```text
refused at check_gate sk-s7s: Command '['git', 'ls-remote', '--symref', 'origin', 'HEAD']' returned non-zero exit status 128.
completed: none
remaining: check_gate, gates
```

## GitHub reads and ownership

- The builder's one authenticated path found was `closeout.py gate`. Its old base lookup asked origin for `HEAD` and, for a separate work branch, the work-branch tip. The build now reads local tracking refs. The coordinator refreshes those refs as before.
- `launch.py`'s default-branch fallback (`gh repo view`), `go-state.py`'s PR lookup (`gh pr list`), and `closeout.py`'s publication and review reads (origin refs, PR JSON, and `pr-assets`) already run on the coordinator side. No direct PR JSON read appears in the build prompt. `skills/code-review/references/receiving.md` describes posting inline GitHub replies; posting remains coordinator work, as does publishing design images.

## Review notes

- **Standards:** No open findings. Start and resume share the same command constructor without changing the existing launch state machine. `git diff --check` passed against the brief's base.
- **Spec:** Fixed the authenticated gate lookup in the coordinator-approved scope extension. GitHub rejected SSH authentication in the build wrapper; local Git and the gate receipt worked. The dry-run substitution is documented above. No work remains on the requested slice.
- **Risk:** No blocking findings. The live probe and final gate show that withholding credentials does not stop local commits or checks. Tests cover a moved origin during publish with a builder receipt present. The exit codes and `base_source` in the receipt distinguish the offline check from coordinator publication. This is launch-environment isolation, not an OS sandbox against arbitrary same-user code. Existing terminals keep their old environment until relaunched. Live checks were on this Linux host; no live agy or macOS probe ran. `closeout.py` may need a merge with the sibling changes named by the coordinator.

## Commits and final gates

- `152953df4f8d0f84c38083cebfd579963f8d2b09` Start dispatch builds without GitHub credentials.
- `f12bb8182ae4c5c01b5caa15d13afb6603f7b415` Record build gates using local tracking refs. This is the passing HEAD.

Credentialless terminal `t35n` ran the updated `closeout.py gate` from the main checkout, with the script from the worktree. The receipt at `builds/sk-s7s/gates.json` has the passing HEAD, `base_source: local_tracking_ref`, and exit 0 for each command, in order:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

The brief's exact main-checkout invocation also returned exit 0 and reused the receipt:

```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-s7s --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Both runs printed:

```text
check_gate sk-s7s: ok
gates feat/sk-s7s-no-gh-creds: ok
```

Scratch terminals for retirement: `t358`, `t35g`, `t35h` (stopped after the scope extension), `t35j`, and `t35n`. All have stopped. The worktree is clean. No push or PR was created.
