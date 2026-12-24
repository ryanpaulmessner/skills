# sk-1fi — Retire research builds awaiting review

## What changed

`closeout.py retire <ticket> --review` removes the build terminal, worktree and local branch after `docket review report`. It requires an existing open review question for each selected ticket. It leaves the ticket, notes and question unchanged: no close, new question or hold. Docket still closes the ticket on Accept.

`--review` is a separate, explicit option, not an inference or a `--keep` variant. The review question already supplies the reason to keep the ticket open. This lets `--close` continue to forward docket's refusal without silently turning a close into cleanup. `skills/dispatch/closeout.md` documents the command at step 8 and what to do on send-back: run a fix round if the worktree exists; otherwise prepare a fresh build with the review question ID and instructions to read every comment.

Per the coordinator's revised criterion, research retirement writes **no factory stage move**. It does not write a `close-out → end` row. How the log ends after Accept is separate work.

## Evidence

- Red: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_retire_on_open_review_preserves_ticket_and_its_review` failed with exit 2 because `retire` did not recognize `--review` as a mode. After implementation it passed.
- Green: four focused CLI tests passed against temporary Git worktrees and fake docket, Herdr and devserve. They cover cleanup without ticket edits, docket's unchanged `--close` refusal, rejection of answered/unrelated/non-review questions, and an unchanged factory log. Mutations removing the question-kind filter or the no-stage guard failed the corresponding tests.
- Doc lookup checks: 5/5 (reporting, missing review, send-back before cleanup, send-back after cleanup, Accept). No child test sessions or preview were started.

## Review notes

- **Standards — Ready.** No findings. The CLI mode is mutually exclusive, reuses the existing retire plan, and validates docket JSON at preflight with the existing ask helpers.
- **Spec — Ready.** No findings against the ticket plus the coordinator's revised stage criterion. Docket and publish code are untouched. Real owner Accept and a real send-back relaunch were not exercised; this build uses the brief's fake-docket seam and does not change those paths.
- **Risk — Ready.** No code findings. The safety fact is that an open question of the right ticket and kind is required before any cleanup, and the mode makes no docket ticket writes. The CLI tests check refusal with the terminal, worktree and branch intact and check the status, notes and absence of ask/hold writes on success (proof level 4). No live research ticket or terminal was retired.

## Commit and integration

`e031caab2c0149bee8495ceebd130d29719c40fb` on `fix/sk-1fi-research-retire`, reviewed against `178f10dbea0a016088b58b4fd1da929d0f98ab14`. A read-only merge preview confirms the unmerged sk-a8h branch conflicts in the two overlapping `closeout.md` hunks. Keep sk-1fi's Research results and step 8 instructions when integrating; keep sk-a8h's changes elsewhere.

## Final gates

All four commands exited `0` at `e031caab2c0149bee8495ceebd130d29719c40fb`. The first wrapper hit the shell tool's 600-second timeout before recording a receipt. The full rerun under `nice` completed with:

```text
check_gate sk-1fi: ok
gates fix/sk-1fi-research-retire: ok
```

Exact rerun from the main checkout:

```bash
(cd ~/dev/utils/skills && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-1fi \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Receipt: `builds/sk-1fi/gates.json`. Wrapper output: `builds/sk-1fi/evidence/gate-run.log`. `git diff --check` is clean. Main-checkout `docket check` returned `valid: true` with no errors and unrelated backlog warnings.
