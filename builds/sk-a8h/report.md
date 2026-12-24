# sk-a8h report: research close-out sends results to owner review

Status: complete. Docs only; no code or script changed. Nothing is pushed or merged.

## What changed

Branch `feat/sk-a8h-research-review` in `~/dev/utils/a8h-research-review`, on top of base `a11e6c2`:

- `skills/dispatch/closeout.md`: new **Research results** section. A research build runs `docket review report <id> --note <path>…` from the main checkout, then stops. No commit, PR, publish or `retire --close`. Covers send-back (read comments with `docket question show <question>`, fix round, re-report) and Accept (docket closes the ticket; act on `<next>`). Step 8 (retire) points research builds here.
- `skills/dispatch/SKILL.md`: wake-table row for `[docket] <id>: the owner accepted the results` (optional `· <next>`): act on `file tickets` / `discuss` / `park`; follow-ups use `--discovered-from <id>` and cite `note#section`.
- `skills/dispatch/launch.md`: fix-round guidance for a research send-back names the review question in `## This round` and requires reading each comment with `docket question show`.
- `skills/wayfinder/SKILL.md`: Resolution row and Work-through step 4 use `docket review report`, never close; step 5 gives the `--discovered-from` / `note#section` rule.
- `skills/research/SKILL.md`: step 4, a research ticket is not closed when findings are written.
- `skills/tickets/SKILL.md`: "Research results (docket)" section: `docket review report`, refusal until Accept, `note#section` citations, no `derived_from`/`cites`.

Close-path sweep (`rg -n research skills/dispatch skills/wayfinder skills/research skills/tickets`): the only close paths were wayfinder's Resolution row and step 4 and closeout step 8. All now handled.

## Evidence

- Probe in a scratch repo (`/tmp`, `docket init --prefix pb`): a `wayfinder:research` ticket set to in_progress; `docket review report pb-erh --note notes/research/a.md` exited 0 and created an open `kind: review` question, and the ticket stayed open. `docket close pb-erh --reason x` refused with "it closes when the owner accepts its results in the window (Results to review)". Scratch repo removed.
- Source check (docket repo, commit aae8c51c, the PR 411 tree): Accept runs CloseTicket and NotifyCoordinator with `[docket] <ticket>: the owner accepted the results[ · <next>]`; `Next` names are `file tickets`, `discuss`, `park`; Send back delivers comments to the asking terminal (the build). The docs match this.
- `python3 scripts/check.py`: 0 errors; always-on 4109/4200 tokens.
- `python3 -m unittest discover -s skills/dispatch/scripts` (3.x): 719 tests, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 719 tests, OK.

## Review notes

Standards: diff is docs only, follows the house docs style. Lines kept short and imperative. Provenance comments on the adapted research and wayfinder skills are unchanged.

Spec: Done-when items met. Every research close-out path uses `docket review report`. The wake table has the accept line. Send-back reading is in the round guidance (launch.md).

Risk: no persistence, wire format, public API, shared config or concurrency change. The docs describe docket behaviour, which was checked against docket source and the probe above, not against a live owner decision (the Accept/Send back buttons are window-only; the CLI has no answer verb for review questions).

Critical/Important: none found.

Unverified / open:
1. `go-state.py` not changed. When docket's `stalled` board is present (current docket), `unreported` comes from docket and the review question excludes an open review from it. The legacy path has no review awareness. After a send-back the question is answered, the ticket is still in progress, and the old report is still current, so it may show as `unreported` until the fix round writes a new report. I could not reproduce this without the owner's answer. Needs a live check or a docket-side decision; not a build change.
2. `retire` has no form that keeps a build's ticket on an existing review question. closeout step 8 says to leave the finished terminal and worktree in place and tell Ryan. This needs a closeout.py change (sibling sk-ujc's area or a new ticket for the coordinator to file).
3. Send-back notice: docket delivers comments to the asking build terminal, not to the coordinator. The wake table has no line for it. The coordinator will see it through `unreported` or the build's report, per item 1.

Discovered work for the coordinator to file (not created here): items 1 and 2 above.

## Commits

- `2b3c52c` docs(sk-a8h): research close-out goes to owner review
- `95eb145` docs(sk-a8h): wayfinder and research tickets are reported, not closed

HEAD: `95eb145`.

## Final gate

`closeout.py gate sk-a8h` at HEAD `95eb145`, branch `feat/sk-a8h-research-review`: `check_gate sk-a8h: ok`, `gates feat/sk-a8h-research-review: ok`.

Gate commands, in order:
1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

## Try it

Not user-facing. No preview, Design or browser checks. Nothing left running. No child sessions were started, so no `hc kill` addresses.

## Remaining work

None inside the brief's scope. Items 1 and 2 above are open and need a coordinator decision.
