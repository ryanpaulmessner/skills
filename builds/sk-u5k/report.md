# sk-u5k report: foreman fork factory spec, design pack and Herdr comparison

Status: complete. Branch `docs/sk-u5k-fork-spec` at HEAD `696f007` (not pushed, no PR, no merge).

## What changed

Three reference copies in `docs/specs/foreman-fork/`, one commit each:

| File | Source (read-only copy in /tmp, from fork daf21da) | Commit |
| --- | --- | --- |
| `docs/specs/foreman-fork/open-factory-spec.md` | `docs/specs/open-factory-spec.md` | `12b29c9` |
| `docs/specs/foreman-fork/open-factory-spec.design.md` | `docs/specs/open-factory-spec.design.md` | `726cf87` |
| `docs/specs/foreman-fork/herdr-comparison.md` | `notes/2026-12-02-research-herdr-comparison.md` | `696f007` |

Each file starts with the two-line header from the brief, which names the source commit (daf21da, 2026-12-10). The design pack has a third header line: the TLA+ model files (`Stage.tla`, `Stage.cfg`) were only in a scratch folder, are not in the fork and are not recreated.

Text otherwise follows the source, except for the scrub below. No other file was touched. Tickets were not changed.

## Scrub (every replacement)

- `brand-cms` (3 in the spec) → "a repository with no forge". "(brand-cms today)" was dropped as redundant; "brand-cms, which is only in" → "a repository with no forge, which is only in"; "giving brand-cms a remote" → "giving a repository with no forge a remote".
- claude.ai artifact URL → "the gap analysis page (not published)" (spec).
- `/private/tmp` paths: "under `/private/tmp`" → "in a scratch folder" (spec); model-files path → "a scratch folder" (design pack).
- `~/` paths: `~/.config/foreman/foreman.toml` → `foreman.toml`; `~/.claude/skills/statechart/scripts/statechart` → `statechart`; `~/dev/foreman` → "the foreman repo".
- Owner's name: 18 occurrences (spec 13, design 2, herdr 3), incl. possessives → "the owner" / "The owner" / "the owner's".
- Card IDs: 7 in the spec, removed, including the "(card 5acd6982)" status cite. "Draft epic: `draft:open-factory-spec` (project `foreman`)" removed.
- Foreman commit SHAs: `f358014` (5 places) → "the foreman base commit"; `605db47` → "the foreman repo at its then-current commit".
- Foreman ticket IDs (`fm-3c3.5`, `fm-zgd.17.6` ×2, `fm-nqk`, `fm-ua3.14`, `fm-ua3.16`, `fm-vg2`, `fm-ua3.8`) → "a ticket", "an open ticket", "five open tickets", "the open empty-prompt ticket".

Kept on purpose (public names, not work identifiers): `foreman`, `herdr`, Warp and its spec repo URL, `github.com/herdrdev`, tmux, "the Mac", `beads_epic_id` (a code identifier in the diagram). The brief's search terms do not match these. Flagged in Review notes for a yes/no.

## Evidence

Scrub search, pasted output (empty):

```
$ rg -n -i "brand|claude\.ai/artifact|/private/tmp|/Users/|ryanpaul" docs/specs/foreman-fork/
(no output, exit 1)
```

Wider sweep over the same folder for `ryan|rpmessner|paul|card [0-9a-f]{8}|fm-|f358014|605db47|~/|/tmp|/home/|claude.ai|@word|brand|account|mac`: only "the Mac" (kept, above), `@snapshot.error` (a code reference in the design pack) and "account" nowhere. No hits for the owner's name, email, account names, IDs, hosts or user paths.

Changed-line counts against the sources (includes header lines): spec 39, design 18, herdr 19. The changes are header lines plus the scrub list above.

Gates, run through closeout at HEAD `696f007`:

```
$ (cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-u5k --gate 'python3 scripts/check.py')
check_gate sk-u5k: ok
gates docs/sk-u5k-fork-spec: ok
```

Direct run of `python3 scripts/check.py` in the worktree: exit 0, "68 skills, always-on ... 0 errors".

Not user-facing: no devserve, walkthrough or browser check, per the brief.

## Review notes

Review of `a11e6c2..HEAD`, run in this session without subagents, Standards then Spec, Risk checked for applicability.

- **Standards:** no findings. The files sit beside `factory.md` and `devserve.md` under `docs/specs/`, as the repo's existing spec convention. `check.py` passes. The pre-commit house guard raised no block on the commits.
- **Spec:** no Critical or Important findings. All three files have the header, the source commit and the scrub. The copies are otherwise the source text.
- **Risk:** not triggered. Docs only: no persistence, wire format, public API, shared config or concurrency.
- **Fixed:** none needed.
- **Open, Minor, for the owner:**
  1. Are the product names `foreman` and `herdr`, the Warp spec URL and "the Mac" acceptable in a public repo? I kept them. `foreman` already appears in the repo's own `factory.md`. Changing them is a separate scrub.
  2. The scrub is term-based (the brief's search list plus IDs, paths and the owner's name). I did not re-read every sentence for indirect identifying detail. The owner should skim the three files once before the public merge.
  3. The spec's own open item (only a coordinator can commit; a gap in the stage machine) stays as the spec states it. It is already a separate ticket for the owner, per the spec.

## Remaining work

None in scope. The coordinator adds the sk-xr6.7 link (not touched here) and publishes.

## Discovered work (reported, not filed)

- The pre-commit hook printed docket warnings on each commit: `sk-98x` and `sk-wd5` have no Go (`docket park-unmarked`); `sk-xr6.5` and `sk-xr6.6` are closed with open blocker `sk-xr6.4`; `sk-98x` and `sk-xr6.4` are claimed with nothing running. Not caused by this change; for the coordinator to triage.

## Try it

Not user-facing. No preview unit, owner or URL. No walkthrough JSON. Nothing to seed or record.
