## Summary

The coordinator launcher gains a form with no screen, for docket's far-coordinators work (docket-4bo.13, docket pull request 159). The docket window calls it on a far machine and reads the terminal's address from stdout.

```text
coordinator-start --headless --json [--fresh | --resume-from ADDRESS] REPO
coordinator-start --headless --json [--fresh | --resume-from ADDRESS] --global

  live coordinator for that checkout?      → reuse it
  else a hung-up one that can be resumed?  → resume it (unless --fresh)
  else                                     → start one
  --resume-from ADDRESS: resume exactly that ended coordinator;
      one already live, a different address, or no resumable session → fail,
      never a fresh start
  verify with hc get: live, role label, working folder
  exit 0, stdout exactly {"address":"t8"}
  any failure: nonzero, plain message on stderr, empty stdout
```

It makes no `herdr-app` call, on start, reuse or resume, and sets no space label. The existing interactive forms and their output are unchanged. The window calls it as `~/.claude/skills/dispatch/scripts/coordinator-start`.

## Try it

On a test machine, in a throwaway git checkout (not a real project):

```sh
~/.claude/skills/dispatch/scripts/coordinator-start --headless --json /path/to/throwaway-checkout
```

Run it twice. Expect the same single line both times, like `{"address":"t1th"}`, and no change of focus in Herdr. Then stop that terminal with `hc kill <address>`.

## Evidence

- **Before:** `--headless`, `--json` and `--resume-from` were unknown flags; a failed launch echoed the whole coordinator prompt in the error.
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 201 tests, OK (rerun by the coordinator). Covers start, reuse, `--fresh`, `--resume-from` with the right address, a wrong address, a live coordinator and a failed resume, both roles, refused flag combinations, and no app call in any case.
- Real run by the build in a throwaway checkout: two calls printed exactly `{"address":"t1th"}`; `hc get` showed it live with `role=coordinator`, that folder and no space label. The terminal was then stopped.
- Refusals run by the coordinator: `--headless` without `--json`, and `--headless --json --focus`, both refused with a usage message.
- `python3 scripts/check.py` → 68 skills, 0 errors.

**Not verified:** a call over docket's far transport, and the `--global` and resume paths against real terminals (fakes only). In the real run the new Claude session stopped at its folder-trust prompt, which nobody answered: a coordinator started this way in a folder Claude has not been trusted in will wait at that prompt until a person answers it.

## Merge Danger

**Door:** two-way

**Blast Radius:** launcher

The flags are new and optional. One shared line changed: `--fresh` and `--resume-from` are now mutually exclusive in the argument parser, which does not affect existing callers.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
