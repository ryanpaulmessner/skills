# sk-xr6.29 — Phase 1 inventory (partial ticket)

Commit: `755c32bdc7e4d8a820716a41290497b1dae15a68`. The dry run now shows grouped Git entry counts under each `untracked or ignored files` keep. `--apply` and the ordered keep rules are unchanged. The allowlist is **not implemented**. No `--apply` ran against a real repository.

## What the dry run found

Ran `nice -n 19 python3 skills/dispatch/scripts/worktree_sweep.py <main-checkout>` from the build worktree for each of the three checkouts. All exited 0. Full per-worktree output: `hc read --lines 1000 t6gz`.

| Checkout | Would remove | Would move | Kept | Untracked/ignored keeps | Entries behind those keeps |
|---|---:|---:|---:|---:|---|
| `~/dev/utils/skills` | 0 | 0 | 12 | 6 | `**/__pycache__/` 401 |
| `~/dev/utils/docket` | 5 | 1 | 105 | 70 | `target/` 1,021,742; `.pi/` 12,328; `**/__pycache__/` 208; `.yye-browser/` 181; 10 other entries |
| `~/dev/dotfiles` | 3 | 0 | 19 | 16 | `.pi/` 16 |

Docket's other entries are one each under `builds/` and `tickets/`, plus `check.png`, `menu-page.py`, `menu-render.py`, `menu-test.log`, `page.png`, `sample.png`, `sheet.html`, and `sheet.png`.

## Proposed allowlist for the owner

| Pattern | Why discard it | Limit |
|---|---|---|
| `**/__pycache__/**/*.pyc` | Python regenerates its bytecode on import. | Only ordinary `.pyc` files under a real `__pycache__/`; preserve unexpected names, symlinks, and nested repositories. |
| Root `.pi/**` | Pi build runtime left behind in retired worktrees. | Only a real, wholly untracked directory. `closeout.py retire` already treats real, wholly untracked `.pi/` directories at any depth as runtime. Propose root-only for sweep because all observed `.pi/` groups were at the root. The owner should know this can include local session or design evidence, not just cache. |
| Docket's root `target/**` | Cargo can rebuild `target/`; this group accounts for nearly all entries in the docket sample. | Only docket's root `target/`, and only after confirming it is an ignored, real, wholly untracked Cargo output directory. Don't match arbitrary `target/` paths in other repos. |

Defer `node_modules/`, browser profiles, and preview data. The first group did not account for any keep in this sample; the latter can hold local state. Do not allowlist `builds/`, `tickets/`, or the standalone files.

**Effect on this snapshot:** Based on group names alone, at most 90 of the 92 untracked/ignored keeps could clear that guard: 6 skills, 68 docket, 16 dotfiles. In skills those six are `cez-home-paths`, `ownercheck`, `sk-xr6.71-closed-design-round`, `sk-zss.6-publish-review-fail-closed`, `xr6-35-spec-epic-retire`, and `xr67-runner-spec`; in dotfiles, all 16 `.pi/`-only keeps; in docket, every untracked/ignored keep except `docket-contextmenus` (browser profile, scratch files, and an entry under `tickets/`) and `docket-mactests` (an entry under `builds/`). Those two still keep. This is a candidate ceiling, **not 90 removals**. Group names do not prove that each entry fits the narrower pattern or that the branch is merged, the loop is ended, or the other guards pass. The follow-up estimate did not run (see refusal below), so the exact keep-to-remove mapping is unverified.

## Verification and review

- **Red:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_worktree_sweep.py -k test_preview_groups_entries_behind_untracked_keep` failed with `AssertionError`: the CLI printed the keep and summary but no group lines.
- **Green:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_worktree_sweep.py` ran 9 tests, all passed. This includes two ignored caches counted together, untracked runtime and scratch entries, a newline escaped in the displayed filename, and a separate `--apply` fixture proving a runtime-only tree stays intact during Phase 1.
- `git diff --check` passed against base `fb7df03363a56ce4b9170a3a1d6497eb190db33b`. `docket check` in the main checkout reported `valid: true`, no errors, and unrelated existing ticket warnings.
- **Standards:** Ready. The diagnostic stays in the sweep adapter and does not change `RULES`; no Critical or Important findings. Did not review unrelated retire or migration code.
- **Spec:** Ready for the Phase 1 decision only. The fixture and live inventory show the requested grouping. The allowlist, its removal tests, and an exact conversion count remain open. No scope creep found.
- **Risk:** Ready for Phase 1. The destructive path never requests the inventory, and the runtime-only apply fixture verified the path and file survived. Existing clean removal, dirty, unpublished, and live cases also passed. Display groups are diagnostic labels, not deletion rules. Did not judge Phase 2 removal safety.

## Gate

`closeout.py gate sk-xr6.29` was launched in `t6h1` after the Phase 1 commit with these commands, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

All seven commands exited 0 at `755c32bdc7e4d8a820716a41290497b1dae15a68`. `hc wait t6h1` returned exit 0; final output: `check_gate sk-xr6.29: ok` and `gates feat/sk-xr6.29-sweep-allowlist: ok`. Receipt: `builds/sk-xr6.29/gates.json` in the main checkout. The worktree is clean. Terminals `t6gz` (inventory) and `t6h1` (gate) exited; no test sessions were started.

Next: get the owner's decision on the list before changing eligibility. Phase 2 must confirm exact matches and downstream keep reasons in a fresh dry run, test the approved removal behavior on Git fixtures, then re-run the gates at the new HEAD.

## Blocked estimate command (not run)

The command guard returned exactly: `BLOCKED: Owner action or unclear target: ask the owner through a docket question.` The estimate was not retried or rerouted. The command below is recorded for diagnosis, not a request to run it:

```sh
hc run --bg --label ticket=sk-xr6.29 --label scratch=1 --name sweep-estimate nice -n 19 python3 -B -c '
import ast, collections, pathlib, runpy, subprocess, sys
sys.path.insert(0, "skills/dispatch/scripts")
import worktree_sweep as sweep
sync = runpy.run_path("skills/dispatch/scripts/sync-main.py")
text = subprocess.check_output(["hc", "read", "--lines", "1000", "t6gz"], text=True)
for section in text.split("=== ")[1:]:
    checkout, _, output = section.partition(" ===\n")
    ticket_repo = pathlib.Path(checkout)
    repo, names = sync["project"](ticket_repo) if (ticket_repo / "docket.toml").is_file() else (None, None)
    repo = repo or ticket_repo
    totals = collections.Counter()
    inventory = {}
    for line in output.splitlines():
        if line.startswith("kept ") and line.endswith(": untracked or ignored files"):
            path = pathlib.Path(line[5:].removesuffix(": untracked or ignored files"))
            inventory[path] = set()
        if line.startswith("  "):
            group, count = line.strip().rsplit(": ", 1)
            group = ast.literal_eval(group)
            inventory[path].add(group)
            totals[group] += int(count)
    print(repo, "untracked keeps", len(inventory), "entries", totals)
    branches = sweep.refs(repo, names)
    records = sweep.recorded_paths(repo, ticket_repo)
    terminals = sweep.terminal_snapshot()
    if terminals is None:
        raise SystemExit("Herdr unavailable")
    original_git = sweep.git
    permitted = {"**/__pycache__/", ".pi/", "**/.pi/"}
    if repo.name == "docket":
        permitted.add("target/")
    def without_untracked(path, *args, **kwargs):
        if args == ("ls-files", "-z", "--others", "--directory", "--no-empty-directory"):
            return ""
        return original_git(path, *args, **kwargs)
    details = collections.defaultdict(set)
    outcomes = collections.defaultdict(list)
    for tree in sweep.worktrees(repo):
        groups = inventory.get(tree.path)
        if not groups:
            continue
        for entry in original_git(tree.path, "ls-files", "-z", "--others").split("\0"):
            if not entry:
                continue
            group = sweep.untracked_group(entry)
            if group == "**/__pycache__/":
                details[group].add(pathlib.PurePath(entry).suffix)
            if group in {".pi/", "target/"}:
                parts = entry.split("/")
                details[group].add(parts[1] if len(parts) > 2 else entry)
            if entry.endswith("/"):
                details["opaque directories"].add((tree.path.name, entry))
        if groups - permitted:
            outcomes["keep: unmatched groups"].append(tree.path.name)
            continue
        checks = []
        for directory in {".pi/", "target/"} & groups:
            dirname = directory.rstrip("/")
            if (tree.path / dirname).is_symlink() or original_git(tree.path, "--literal-pathspecs", "ls-files", "-z", "--", dirname):
                checks.append(dirname)
        if "target/" in groups:
            ignored = subprocess.run(["git", "-C", tree.path, "check-ignore", "-q", "target/"], check=False).returncode == 0
            if not ignored or not (tree.path / "Cargo.toml").is_file():
                checks.append("target/ not ignored or no Cargo.toml")
        if checks:
            outcomes["keep: directory checks " + str(checks)].append(tree.path.name)
            continue
        try:
            sweep.git = without_untracked
            decision = sweep.inspect(repo, tree, terminals, branches, records, True)
        finally:
            sweep.git = original_git
        outcomes[decision.action + ": " + decision.reason].append(tree.path.name)
    for key, values in sorted(details.items()):
        print(key, sorted(values))
    for key, values in sorted(outcomes.items()):
        print(key, len(values), ", ".join(values))
'
```
