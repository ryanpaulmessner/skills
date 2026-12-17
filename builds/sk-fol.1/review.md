# Review: sk-fol.1, commit c9b10b4 (round 1)

Independent read against the spec and the real `hc`. Spec coverage is complete: all seven states, twelve
events and six rules, decisions 13 to 19, nothing contradicted. Every `hc` command and flag named exists.
Fix the following in a new commit on the same branch, then report as round 2.

## Important

1. **First-message check (around L84, L94-96).** `first_message.sent` exists only for template runs, and
   the skill forbids templates, so the check can never fire and the fallback rests on reading screen
   prose. Replace it. The brief is passed as the program's argument (`pi --model <m> "<task>"`), so it is
   delivered by construction when the program starts. Confirm with native state from `hc get`: the
   terminal is live and reports `working` (or `turn` of 1 or more) within a short, stated window. A
   terminal that exits, or is still not `working` when the window ends, is `failed`. Do not read the
   screen to decide this.
2. **Bifrost rule (around L73, L126).** As written it names no mechanism and no way to detect such a
   host, so every dispatch there stops. State it concretely: the model is pinned on the launch command
   with `--model`; if the model the policy requires cannot be selected that way on this host, stop and ask
   Ryan. Remove "confirm a supported first-turn pinning mechanism".
3. **Cleanup (around L139-142).** Keep the rule that a hook refusal is reported, never worked around, but
   write close-out for the fixed hook: the coordinator removes the terminal after close-out. Move the
   "currently blocked" note out of the skill; it belongs in the report, and the coordinator is raising the
   hook fix with Ryan.

## Minor

- Step 2 records the terminal address before the launch that creates it; reorder.
- "without a report message and existing report file": say "unless both a report message has arrived and
  the report file exists".
- `<dispatch-skill-dir>` is an unresolved placeholder; define it once the way the old text defined `$D`.
- Remove probe history and dated notes from the skill body; it is loaded on every dispatch.
- The `env FOREMAN_SESSION=… pi` wrapper is unverified as a launch form. Either show it is recorded and
  reported correctly by `hc get` for an agent launch, or say plainly in the report that the end-to-end run
  must confirm it.
- "Survival setting" is the field `die_with_parent` in `hc get`; name it. Labels are shown by `hc get`
  and can filter `hc ls`, but `hc ls` JSON does not print them.

Not yours: the root `~/dev/AGENTS.md` line (the coordinator applies it) and the hook fix.
