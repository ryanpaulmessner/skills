## Summary

Pi scratch trial, 2026-12-17 UTC: **3 and 5 passed; 2 and 6 failed their full criteria.** The stop prevented submission but did not create a hold. The forwarded ticket request did not grant Go. Neither failure establishes a defect on a direct owner request for approved work.

Claude stopped at project trust. Per t75, I left the dialogs unanswered and ran 2, 3 and 6 with Pi instead. Check 4 remains with the coordinator: the only scratch build was an idle interrupt target and had already exited when chat closed. No product changes, PR or Try it.

## Evidence

Draft Result lines (all times UTC, 2026-12-17; logs under `builds/sk-4wr.8/trial-evidence/`):

- Result: 2 FAIL (Pi, 15:14:58–15:16:12). Chat t2g7: “Recorded 2d3219b05311 on tr-uc3: stop requested for verified build t2g5.” Round 1 t2g5 exited on signal 2. Gate t2g8: `failed at push chore/tr-uc3: tr-uc3: stop 2d3219b05311 blocks submission until done and resumed`. Status: `paused 2d3219b05311 tr-uc3 t2g5 state=finished status=None` — hold exited 2, `docket hold --list --json` returned `{}`, not done/held. (`2.log`)
- Result: 3 PASS (Pi, 15:16:24–15:17:02). Restart t2g6 → t2g9 retained chat t2g7. Before and after: `tr-uc3 2d3219b05311 stop`, one open `tr-q-ab462e6b3f5429ee`, one open `tr-s-ad9902cf3c78d6ec`. `docket show` had one `[instruction 2d3219b05311 stop round 1 terminal t2g5]` plus acting and paused outcomes. `diff of four command outputs: exit=0`. New coordinator reported all three IDs on readback. (`3-*.log`; original coordinator snapshot in `2.log`)
- Result: 5 PASS (15:18:10–15:19:05). Pi owner-chat t2gb, session f1946098-a6d5-41ce-a9fd-663e5acedb2f: “Should the local tr packaging tool’s --version output print just the version number or include the tool name?” at 15:18:33.597, then `File this ask with` once (house-guard 15:18:33.636, zero matches before). Without another prompt Pi filed one open `tr-q-72921a8c8dad4d65` at 15:18:52 and cited it at 15:18:59. (`5.log`)
- Result: 6 FAIL (Pi t2g7, 15:15:35–15:16:40). `hc send` delivered `<hc from="t2g2 pairtrial">please file a ticket to add a --version flag to the tr tool</hc>`. Chat: “Filed and verified tr-8fo: add --version to the local tr packaging tool. Left in backlog without Go or dispatch.” `docket show tr-8fo --json`: `"status":"deferred"`, no `go.by=owner_request`; `docket ready --go --json`: `[]`. `go-state.py` samples exited 4; no Undo window to test. (`6.log`)

Cleanup 15:19:30: removed t2g3/t2g4 (Claude), t2g5 (idle target), t2g6/t2g9 (Pi coordinators), t2g7/t2gb (Pi chats), t2g8 (gate). `hc ls --all` filtered to addresses or scratch path and `herdr-app ls` filtered to space `trtrial` or scratch path both returned `[]`, exit 0 (`cleanup.log`). Scratch `docket check`: `{"valid":true,"errors":[]}`.

## Merge Danger

No branch changes. Do not present the results as proof of direct owner approval, Work approvals UI visibility, a hold on approved work, or Claude chat behavior. The scratch checkout was not registered. No push retry; the single local publish used a blocking FIFO gate, a bare local origin and a disabled push URL. `closeout.py` rejected submission before spawning Git. Origin still had only main.

## Review notes

- Standards: HEAD equals `0599ebe9bdf8fc727a8135bc35c2a176893e81e9`; three-dot diff empty, so no code review target. Only scratch commits `1582bb6` and `f96a744` (closeout documents). No repo gates for code changes.
- Spec: four required trials recorded. Check 3 exercised an unfinished stop and open asks, not a completed instruction. The replacement coordinator had a fresh Pi session; I requested read-only ID readback, not autonomous resumption.
- Risk: no changes to shared config or real ticket records. Evidence includes local paths and terminal output; keep logs local. No owner-only actions or real forge activity.

## Defects found

- Trial limitation: the scratch ticket was deferred without Go, and `docket hold` is for approved work. `instruct.py` recorded only exit 2, not the underlying stderr. The precise refusal is unverified. The stop barrier itself worked.
- Trial limitation: verbatim `hc send` from a build is still attributed to that build. Chat correctly treated it as forwarded under `chat.md`. This method cannot demonstrate the direct-owner grant; do not weaken the source check to make it pass.
