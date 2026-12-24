---
id: sk-xr6.73
title: "Declare dispatch's support for docket's consumer contract v1"
type: chore
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-23
close_reason: "Merged in PR 352 at 97e3f55; approved at 8bb5e12"
stage: "end"
---

## For you

A docket install no longer waits on the dispatch launcher once dispatch has checked docket's contract v1 and declared it understands it. Without this, every docket install on a machine names the launcher as behind and refuses unless run with `--accept-behind launcher`.

**What happened**

docket-nwi.35 merged (docket pull request 507, 3e2e00f5, 2026-12-21): docket publishes a consumer contract with `docket contract --json`, and its installers stop when a consumer's declaration is missing or older. The launcher is the first consumer in its rollout order. Details: `builds/docket-nwi.35/report.md` in the docket main checkout. The installed docket here doesn't have `docket contract` yet.

**Wanted**

- Dispatch reads `docket contract --json` and checks that every `pickup_values` entry is one `go-state.py`/`launch.py` handles (notably `granted`), and that each `launcher_fields` field it uses is listed. An unknown pickup value or a missing field fails with a message naming it.
- Something in this repo that runs on install (`scripts/link.py --apply`, or a small step it calls) writes `{"version":1}` to `~/.config/docket/consumer-contract/launcher.json` only after that check passes against the installed docket.
- Two later launcher items follow when their docket pull requests merge: docket-nwi.33 (`docket slot redeem TICKET JOB ID --json` for every grant) and docket-nwi.41 (new `launcher_fields` entries). Not in this ticket.

## How to check

- A test with a fake `docket contract --json`: v1 as printed in the docket report passes and writes the declaration; an extra pickup value, or a field dispatch uses that isn't listed, fails, names it and writes nothing.
- On this machine after docket's v1 install: `cat ~/.config/docket/consumer-contract/launcher.json` prints `{"version":1}`, and a docket install doesn't name the launcher as behind.

## Visual change

No

## Notes
- 2026-12-23 user: [instruction be16f2fb124e] Owner-chat, 2026-12-23: the desktop docket window now shows "Issue chat unavailable. Update Skills to install a newer coordinator-start" on every screen and hides Chat about this, because docket-1ph.11 (merged 2026-12-22) requires ~/.config/docket/consumer-contract/launcher.json with issue_chat true and the resolved coordinator-start path, and nothing writes it yet. Owner: "i get this banner at the top fo the screen constantly now". Docket side filed as docket-1ph.15. Please make sure this ticket writes launcher.json with issue_chat true for a coordinator-start that supports --issue, and treat it as urgent; tell the docket coordinator what fields it writes so docket-1ph.15 agrees.
- 2026-12-23 user: [instruction be16f2fb124e acting] Build t7bb running; adding issue_chat and coordinator-start path to the declaration it writes
