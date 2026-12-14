# Review: sk-fol.1 round 2, after the watched end-to-end run (2026-12-12)

The run passed: launch, startup check, question to the coordinator, Ryan's answer back, report file and
message, close-out, terminal and space gone. Evidence: `builds/sk-fol.1/evidence/`. Three small fixes from
it, in one new commit on the same branch, then report as round 3 (`report-r3.md`).

1. **Model must be one pi is logged in to.** A launch with `--model anthropic/...` sat live and idle with
   "No API key found" on screen and never reached working; the 60-second startup rule caught it. Add to the
   launch step: choose the model from `pi --list-models` for a provider pi is logged in to (the default
   provider is in pi's settings); name this as the usual cause of a failed startup.
2. **`hc` records the program as `env`, not `pi`**, with the `env FOREMAN_SESSION=…` wrapper (`agent` is
   `env` in the launch reply, null in `hc get`). Status, turn and labels still report correctly. Say so
   where the skill tells the coordinator what to check, so nobody treats the missing agent name as a fault.
3. **The space is titled after the working folder**, not the `herdr.space` label value. Say that the
   label groups the build into its own space and the visible title comes from the folder, so name the
   worktree folder after the build.
