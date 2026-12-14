# sk-nda.14 and sk-nda.15

Branch `feat/sk-nda.14-approved-check`, reviewed against `467b72a5785db2c3b785bb93bc57a4b13f0edd36`. Only the six allowed files changed. Untracked `.pi/` present at entry remains untouched. No terminals started, pushes, PRs or merges.

- `537245d498780431c7f9191fcb9e8c67feabad26`: `closeout.py approved` shares retire’s exact-URL approval check. Prints the standalone merge command without running it. Step 6 retains manual verification for records PRs.
- `de4d6bdbd223bb50749ee2cafdbcffc3d17a0d0a`: `launch.py fill` validates named sections before atomically replacing the recorded brief under the same loop lock as start. Updated launch instructions.
- `76762046282ff1b04951c2bfd599592e035f8710`: keep approval completion in the plan executor.

## Evidence and review

CLI tests failed first (unknown subcommands), then passed in scratch repos with launch-generated loops, real docket document paths including brief-r2, bare origin and fake forge/terminal/preview tools. Additional red cases caught an old merged PR masking an open one and a 0600 brief becoming 0644. Both fixed.

- Standards: fixed the early return in `closeout.py` that bypassed the final `step`. No open findings.
- Spec: tested exact output, no PR, unanswered, declined, wrong URL, already merged, chat only outside config, retire checks, and no merge invocation. Fill tests cover literal multiline text, no blanks, self, missing/unknown together and separately, empty/duplicate sections, byte-identical refusals, and successful start. No open implementation findings.
- Risk: verified CRLF body and permissions survive replacement; previous-round brief untouched. Held the scratch loop lock externally: both commands exited 2 with `launch: [Errno 11] Resource temporarily unavailable`, brief unchanged. After unlocking, fill succeeded and start returned fake `t9`. No open findings. Live publication and launch excluded by build rules.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 129 tests in 74.109s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], warnings: stale go marks on closed tickets sk-8d0 and sk-9ro.5 (owner only).
- `git diff --check 467b72a5785db2c3b785bb93bc57a4b13f0edd36...HEAD`: exit 0, no output.

## Try it

From `/home/rpmessner/dev/utils/skills` after publishing this build and receiving Ryan’s approval, run the new script from the build worktree:

```bash
python3 /home/rpmessner/dev/utils/skills-approved/skills/dispatch/scripts/closeout.py approved sk-nda.14
```

Expected (actual URL and PR number assigned on publication):

```text
approved <url>
gh pr merge <number> --merge
```

Run the printed command separately. Before approval expect refusal, exit 2. After merge expect only `already merged <url>`.

Remaining coordinator acceptance: use approved for one real merge and fill for one real prepared brief before closing the respective tickets. Only sk-nda.14 was updated to in_progress.
