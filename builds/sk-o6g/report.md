# sk-o6g report: remove tracked beads skill

## What changed
- Deleted the git-tracked `.agents/skills/beads/` folder (`SKILL.md`, `agents/openai.yaml`) with `git rm -r`. The now-empty `.agents/` directory is gone too.
- Commit `20c8c26` on `chore/sk-o6g-beads`: `chore(sk-o6g): remove tracked beads skill from Pi skill list`. Two files, 84 deletions, no other changes.
- Not pushed, no PR, no merge. Untracked `.pi/` in the worktree was already there and is left alone.

## Evidence
- `git ls-files .agents/skills/beads` prints nothing.
- `rg -n "\.agents/skills/beads" .` finds no live reference. The only hits are historical records under `builds/` (sk-52z.3, sk-vlh, sk-mav). Those are reports, not config.
- Outside the repo, `~/.agents/skills`, `~/.pi/agent/skills` and `~/.claude` have no `beads` link or entry.
- `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`, exit 0.
- Closeout gate recorded at HEAD `20c8c26578211cb6c1677ae246baa4668eab01e8`:
  `closeout.py gate sk-o6g --gate 'python3 scripts/check.py'` → `check_gate sk-o6g: ok`, `gates chore/sk-o6g-beads: ok`.

## Review findings (code-review, run in this session)
- **Standards:** Pure deletion, no code. Commit message follows the `type(sk-id): summary` form. Nothing to fix.
- **Spec:** Goal met. Done-when `ls-files` and `rg` checks pass. Off-limits paths untouched (`skills/`, `catalog.toml`, global links, sibling tickets' areas).
- **Risk:** No persistence, wire format, public API, shared config or concurrency touched. The only effect is that Pi no longer offers the `beads` skill in this repo. Nothing in the house set loads it. No critical or important findings, so no fixes were needed.

## Unverified
- I did not start a fresh Pi session to confirm `beads` is absent from its skill list. The check is based on the git state and the absence of any link to the folder. The ticket allows either check.
- The `sk-vlh` brief notes that `docket check --all` in the main checkout flagged `.agents/skills/beads/SKILL.md`. That should clear once this change reaches the main checkout. I did not run `docket check` there, because the brief limits docket use to read-only commands.

## Remaining work
None for this ticket. Publication is the coordinator's.

## Discovered work
None to file.

## Try it
Not user-facing. No preview, browser or walkthrough.
