---
name: verify-merge-approval
description: Check the pinned merge approval contract in `closeout.py approved`, the merge guard and docket. Use before committing a change to approved, require_approval, gate_record, require_gates, passing or build_pull in skills/dispatch/scripts/closeout.py, to merge-approval.py in the dotfiles hooks, or to the JSON that docket pull show prints.
---

# Verify merge approval

`check.py` runs the real `closeout.py approved` and the real merge guard (`~/.claude/hooks/merge-approval.py`) against a fake GitHub, docket and `gates.json`. Between any two reads the code makes, the fake world may change: a push, the owner's Approve, checks going green or red, a regate, a close or a retarget. Every order of those changes is tried, up to a bound. No verifier runs on this Python, and a TLA+ model would check a hand copy of the conditions; the risk here is a condition going missing in the code, so the code itself is run.

Run everything from the repo root. `V` below is `.claude/skills/verify-merge-approval`.

## The rules

| Rule | Promise | Harm when it breaks |
|---|---|---|
| `ApprovedMerge` | Whatever head an agent pins, a `gh pr merge` that the guard lets through lands only on a commit docket allowed by direct approval, carried approval or records-only permission. | Code the owner never saw is merged into main. |
| `VerifiedPin` | `closeout.py approved` prints a merge command only when it pins a commit docket allowed, that was the head of the open pull request into the base, whose PR checks passed, and (with a ticket) that `gates.json` recorded as passing. The guard reads the printed command as that pull request and pin, and the `approved` stage is logged once, for that commit. | The coordinator is handed a merge command for a commit whose gates or checks never ran, or the stage log says a commit was approved that was not. |
| `ExactRecord` | Both guards take a `docket pull show` answer only with exact `version` 1, this `pull`, `head` equal to the pin and `approved` true. `owner_approved` permits an optional valid `approved_at`; `records_only` permits only null or absent `approved_at`. `approval_carried` adds a required 40-hex `approved_head` and uses the owner time format. No extra fields or other reasons count, including `blocked`. | A refusal, an error report or a changed docket format is read as approval. |
| `ExactGates` | `approved <ticket>` takes `gates.json` only with `tip` equal to the head and a non-empty list of gates that all exited 0. A reused pass may differ from the tested tree only at the exact paths recorded from publish’s documents commit. | A failed or stale gate run counts as passed. |
| `ChecksPass` | `approved` takes a `statusCheckRollup` only when it is a list in which every check run completed with success, neutral or skipped and every commit status is success. | A pull request with failing or unfinished CI is called ready. |

## Does your change touch it

| Code | Where | Rules |
|---|---|---|
| `approved`, `require_approval`, `build_pull` | `skills/dispatch/scripts/closeout.py` | `VerifiedPin`, `ExactRecord` |
| `gate_record`, `require_gates` | `skills/dispatch/scripts/closeout.py` | `VerifiedPin`, `ExactGates` |
| `passing` | `skills/dispatch/scripts/closeout.py` | `ChecksPass` |
| `require_approval`, `valid_approved_at`, `target`, `checkout`, `read_json`, `checker` | `~/dev/dotfiles/agents/claude-hooks/merge-approval.py` (installed at `~/.claude/hooks/merge-approval.py`) | `ApprovedMerge`, `ExactRecord`, `VerifiedPin` (reads the printed command) |
| What `docket pull show <url> --json` answers | docket `crates/docket-cli/src/pull.rs` (`lookup`, `show`), `crates/docket-core/src/pull/receipt/store.rs` (`check`, `merge_verdict`, `allows_records`); copied by hand into `World.pull_show` in `V/world.py` | all |

A new caller of `require_approval`, a new external command inside these functions, or a new field in what they read is a change here even if no listed line moved.

**Sync commits.** The check was last confirmed to describe the code at:

- skills `ceb12d439d43723191b73ffe74380eae1335c91f`
- dotfiles `f8996d2453c8d4980f14bcfae98a3105a466e2f6`
- docket `a06b132fabe9f8bf3f1b0653199b6004657faa2d` (includes carried approval, both records-only paths, work-branch records and the blocker verdict)

To see what moved since:

```sh
git log --oneline ceb12d439d43723191b73ffe74380eae1335c91f..HEAD -- skills/dispatch/scripts/closeout.py
git -C ~/dev/dotfiles log --oneline f8996d2453c8d4980f14bcfae98a3105a466e2f6..HEAD -- agents/claude-hooks/merge-approval.py
git -C ~/dev/utils/docket log --oneline a06b132fabe9f8bf3f1b0653199b6004657faa2d..HEAD -- crates/docket-cli/src/pull.rs crates/docket-core/src/pull
```

The first two are checked against the real files on every run, so commits there only matter if they added something the fake world does not model. The docket one is a hand copy: if it lists commits nobody compared with `World.pull_show`, ask the user to run `/maintain-formal-verification-skill`.

## Run

```sh
python3 .claude/skills/verify-merge-approval/check.py
```

About 30 seconds, Python 3 only, no network. It checks the `closeout.py` of the checkout you run it in and the installed hook. To check a hook you are editing in a dotfiles worktree, add `--hook <path>/agents/claude-hooks/merge-approval.py`; `--scripts <folder>` does the same for a `closeout.py` elsewhere. `--changes 3` allows three world changes per run instead of two (several minutes); use it before a commit that reorders reads in `require_approval`.

- Exit 0 and `check: no rule breaks`: the baseline today.
- Exit 1 and one `BREAKS <rule>: <problem>` block per problem. Each block is the shortest run that shows it, step by step: the start state, each answer the code got (`gh pr view -> head A, OPEN into main, checks pass`), each `world:` change in between, and what the code then printed or merged. `A` and `B` are two commits.
- Exit 2 and `check: could not run` or `nothing was ever accepted`: the check is out of step with the code. Never a finding. See the next section.

## Read a BREAKS block

1. Read the steps as a story about the real commands. Could each `world:` line really happen at that moment (someone pushes, Ryan clicks Approve, CI finishes)? The world is allowed to do anything GitHub and docket allow, so the answer is nearly always yes.
2. Open the function the table names and find the read whose answer was used for the wrong commit, or the condition that is missing.
3. Decide:
   - The steps can happen and the code prints or merges as shown: **a bug in the code.** Report it with the steps. Do not edit the rules, the lists of answers or `world.py` to make it pass.
   - A fake answer is not what the real program gives (docket changed its JSON, `gh` returns another shape): **the fake world is wrong.** Fix `World` in `V/world.py` from the real program's source or output, and say what was wrong.

## When the change is intended

- **A condition moved or was rewritten, same behavior:** nothing to edit. Run `check.py` and `mutants.py`. If `mutants.py` says `could not run: expected exactly one '<text>'`, the source text of that broken variant no longer exists: update its `old` text in `MUTANTS` to the new wording of the same condition.
- **`check: could not run: <command>`:** the code now runs a command the fake world has no answer for. Add the answer to `World.call` in `V/world.py`. If the command reads something that can change (a head, a state, a file), give it a `self.read('<name>')` first so the world can change before it, as `pr_view` does.
- **`could not run: ... refuses ..., which <rule> says it should take`:** the code now refuses an answer the rule calls exact. If the stricter contract is intended, change the `exact` test in that rule's list in `check.py` and the rule's wording above.
- **A new thing must be verified before the command is printed** (say, a review state): add it to `Start` and `World` with a `was_...` set, add its changes to `World.actions`, add the matching line to `Checker.pin_problems`, and add a broken variant to `MUTANTS`.
- **docket's answer changed:** update `World.pull_show` and the `fields` in `Checker.exact_record` from the docket source, then move the docket sync commit.
- Then run both, and require `mutants.py` to exit 0:

  ```sh
  python3 .claude/skills/verify-merge-approval/check.py
  python3 .claude/skills/verify-merge-approval/mutants.py
  ```

  `mutants.py` loads the code with one condition removed at a time and requires `check.py` to report that rule broken. A `MISSED` line means that condition can be deleted without the check noticing: fix the check before you trust a pass.
- Move a sync commit above only after you have read the diff of that repo's covered files since the old commit and confirmed the table and `world.py` still describe it.

## Scope

Checked: every order of up to 2 world changes (`--changes 3` extends the bound) between reads of `approved <ticket>`, `approved --pull`, or guarded `gh pr merge`. The two-commit model covers open policy and a non-default work branch with recorded and unrecorded pulls. It models ordinary changes, heads changing only `tickets/` or `builds/`, and a clean merge B eligible to carry approval from A. An open blocker stops direct or carried approval but not records-only permission; an unreadable blocker can return `unavailable`. The per-answer rules also try malformed carry and blocker records, and carried approval for the wrong pin.

A pre-carry merge hook may still refuse a valid `approval_carried` answer. The model requires `approved` to take it and tests that neither consumer takes an invalid answer. It does not require the installed hook to have enabled carry.

Assumed, not checked:

- GitHub merges with `--match-head-commit <sha>` only while the pull request is open and its head is that commit.
- docket answers as its source did at the docket sync commit, and approval records are never deleted.
- The build's `loop.md` names the pull request's branch (`build` is replaced by a stub), `docket pull checkout` says the checkout is tracked, and there is one pull request for the branch.

What a pass does not say:

- That the checks, gates or blocker verdict remain current at the moment of the merge. Each fact must hold when read, not after the read.
- An empty check list counts as passing (a repo with no CI). That is how `passing` is used today, and `ChecksPass` accepts it.

Not covered:

- `closeout.py queue` and `hand-over`, which also call `require_approval` (the `queue` branches inside it never run here) and refuse `records_only` (unit tests cover that), and the legacy branch for a docket without `pull checkout`.
- How docket reads work-branch records, checks linked-repo freshness, classifies files or checks, or proves a carry from Git and the visual-change rule. The model supplies those facts; it tests the consumers of docket's verdict.
- The shell walker in `block-dangerous-shell.sh` that finds `gh pr merge` inside a command line and calls the guard, and pi's house-guard wiring.
- docket itself: the Approve button, the record files, `docket pull checkout`.
- A merge made outside an agent session, and GitHub branch protection.
- The stage log around `approved`: use the `verify-factory-stage-log` skill.
