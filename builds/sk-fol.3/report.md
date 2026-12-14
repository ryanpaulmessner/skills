# sk-fol.3 report

Complete for the brief's repo scope. No push, PR, merge, ticket edits, child agents, unit changes or machine-config edits.

- Worktree: `/home/rpmessner/dev/utils/sk-cleanup`
- Branch: `feat/sk-fol.3-delete-old-scripts`
- Base: `6da67649051cebd365b555af97431ee08c1f0206`
- Commit: `21ada29edfbeb7177b7b179cdd28ff5baf2a0a09` (`chore(sk-fol.3): remove retired build transport`)
- Commit hook passed: `tickets valid`.
- Final tracked worktree clean. `git status --short` shows only the pre-existing untracked `.pi/`, left untouched.

## Changed

Deleted 18 files: the three pi launcher/wait/pane scripts, scratch-pane check, their two test files, foreman sender, all six foreman-wait extension files and all five session-launch templates. Deleted scripts were not executed.

`preview-cleanup.py --list-stale` now uses only offline document/ticket reads: closed means stale; open/in_progress means retain; unreadable or invalid status means unknown and a failing exit. Exact-owner cleanup is unchanged.

Removed the tight-spec board event and obsolete board-sender/banners from foreman, flow, wayfinder and to-tickets. Flow now points to Herdr and coordinator-mediated questions. Foreman's report-path instructions use the dispatch brief instead of the deleted launcher's `--report` flag. Offline ticket/document verbs and publication approval rules remain. Always-on cost fell from the brief's ~2477 to ~2468 tokens.

## Acceptance evidence

Run from the worktree after the commit. Empty search output below means exit 1 (no matches), not an unchecked search.

### 1. Retired transport files absent

```sh
git ls-files | rg '(^pi/foreman-wait/|skills/dispatch/scripts/(pi-pane|pi-wait|pi-window|scratch-pane-check\.py|test_pi_wait\.py|test_pi_window\.py)$|skills/foreman/(scripts/foreman-send|templates/session-launch/))'
```

Output: none; search exit 1. The commit deletes these files, not merely their references. Devserve's separate preview tmux backend stays: it is not build transport.

### 2. No skill commands use foreman service verbs

```sh
rg -n 'foreman[ \t]+(ask|wait|answer|card-reply|epic|dispatch|progress|report|review|changes|commit|attach|detach|session|coordinator)\b|start_spec|card-reply|--overlay' skills
```

Output: none; exit 1. Also inspected the broader foreman/board search for indirect instructions; remaining foreman commands are offline ticket/document operations.

### 3. No skill references deleted scripts; obsolete banners gone

```sh
rg -n 'pi-pane|pi-wait|pi-window|scratch-pane-check|foreman-send|foreman-wait|session-launch|[Bb]oard parked|board is parked' skills
```

Output: none; exit 1. Historical build briefs/reports and tickets were not rewritten.

### 4. Skills check and house-guard pass

```text
$ python3 scripts/check.py
68 skills, always-on ~2468/2500 tokens, 0 errors

$ node pi/house-guard/test.ts
all ok
```

House-guard printed an `ok` result for every case, including allowed named-feature pushes, forbidden default/force pushes, allowed non-force git deletion, forbidden destructive commands, secret checks and missing-hook fail-closed handling. Exit 0. No house-guard file changed.

### 5. Units remain disabled

```text
$ systemctl --user is-enabled foreman-web foreman-worker foreman-tmux
disabled
disabled
disabled
```

Exit 1 is systemctl's expected result for disabled units. No units were started, stopped or changed.

## Test-first preview change

Seam: the real preview-cleanup CLI, with subprocess-boundary devserve/foreman fixture executables. The foreman fixture rejects anything except the offline show shape.

RED, before changing production code:

```text
$ python3 -m unittest discover -s skills/dispatch/scripts -p test_preview_cleanup.py
Ran 11 tests in 1.315s
FAILED (failures=3)
```

The mixed-ticket test and both open/in_progress subcases failed because the existing CLI tried `foreman show ... --overlay --json`, returning unknown instead of a successful retained classification. This establishes the forbidden board read at the CLI boundary.

GREEN after removing the overlay read: 11 preview tests passed. Coverage includes closed-ticket stale output, open/in_progress retention, warning/empty/unrecognized status as unknown, read-only listing, exact-owner removal, unrelated/main preservation, malformed listing, missing CLI and cleanup failures.

Final remaining-script suite:

```text
$ python3 -m unittest discover -v -s skills/dispatch/scripts -p 'test_*.py'
11 preview-cleanup tests: ok
3 ready-repos tests: ok
1 try-it brief test: ok
Ran 15 tests in 1.298s
OK

$ foreman check
tickets valid

$ git diff --check
(no output; exit 0)
```

Final protected-path check:

```sh
git diff 6da67649051cebd365b555af97431ee08c1f0206...HEAD --name-only -- pi/house-guard tickets skills/dispatch/scripts/ready-repos.py skills/dispatch/scripts/test_ready_repos.py skills/dispatch/scripts/test_try_it_brief.py
```

Output: none. The preserved scripts/tests and protected paths are unchanged.

## Standards review

Reviewed in this session, before the Spec axis, against the named base: one commit, 25 files, 28 insertions and 1451 deletions. Used local AGENTS/CLAUDE instructions and the code-review standards baseline.

No open Critical, Important or Minor findings. The status check is a small classification, not a new lifecycle; no state-machine abstraction is needed. Tests exercise CLI output and retention at subprocess boundaries. Skill changes remove stale instructions without changing ticket decisions or adding a replacement transport.

Fixed during inspection: the stale foreman `--report` launcher instruction, flow's old close-out pointer and flow's direct-to-user build-question wording. These now agree with dispatch.

Declined to judge: external machine configuration and unrelated devserve backend implementation, both outside the brief. Verdict: Ready.

## Spec review

Ran after Standards against sk-fol.3, its note, the brief and decision 20. All five ticket acceptance lines have evidence above. Remaining script tests pass; no deleted-script references remain in skills. The foreman service remains disabled. The preview status rule matches orient, and ticket decisions/approval policy are preserved.

No open findings. Declined to judge: removal of the pi configuration link, explicitly assigned outside this repo; historical tickets/build records, explicitly preserved. Verdict: Ready for coordinator close-out.

## Remaining work and limits

- Coordinator must remove the dangling machine pi link/config entry for `foreman-wait`. I did not inspect or edit `/home/rpmessner/.pi`, as directed.
- Coordinator owns publication, ticket closure and terminal cleanup.
- No live preview was deleted or real service restarted for testing. Preview behavior was verified through the CLI fixtures, not against live user previews.
- No browser check applies. No fresh-agent skill behavior trials were run: this brief prohibits child agents. Documentation verification was by diff/reference inspection and search, not a claimed agent-behavior experiment.
- Historical docs may still name retired files; active skills do not.
