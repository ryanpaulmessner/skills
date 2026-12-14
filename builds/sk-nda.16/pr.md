## Summary

The tickets skill now says how a repo gets into the owner's docket config, and what it means when docket warns that it isn't there.

```text
Onboard a repo to docket (tickets SKILL.md; dispatch points at it)
  owner approves first (a question in a configured repo, or chat); never as part of another task
  in the target repo's main checkout:
    1. docket init            (--adopt if tickets/ exists without docket.toml; skip if docket.toml exists)
    2. docket check           (stop if it fails)
    3. docket repo request    (only Ryan adds it, from the docket window; never edit his config)

  question new / step create / hold warns "repo not in the owner's config"
    -> the record will not reach him: request the repo, or ask in chat

  pull request in an unlisted repo
    -> name it to Ryan in chat or request the repo; never a merge question (docket refuses one)
```

## Try it

Nothing to run by hand. The coordinator followed these same three commands for GW2 on 2026-12-14, on the owner's approval: `docket check` was valid and `docket repo request` printed `"Requested"`.

## Evidence

- **Before:** five fresh sessions given the two skill files: 0 of 5 knew the command order or what the warning implies; one said "Neither skill specifies the exact migration commands, their order, or who adds the repo".
  **After:** 5 of 5 gave `docket init --adopt`, `docket check`, `docket repo request` in the main checkout, said only Ryan adds it and that the config is not edited; 5 of 5 said the record won't reach him and offered the request or chat, with no merge question for the pull request.
- `python3 scripts/check.py`: 0 errors, always-on budget unchanged; `dispatch/SKILL.md` is 9,744 bytes (cap 9,800). Rerun by `closeout.py publish` on the merged branch.

**Not verified:** the sessions are dry runs on one prompt. Whether pull requests opened before a repo was added appear on the Pull requests screen is not something the skill claims.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Skill text only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
