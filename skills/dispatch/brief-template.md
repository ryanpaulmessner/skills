Agy test-session model: google-ai-ultra/gemini-4-neon

# Brief: {tickets}

## This build
- Ticket: {ticket}
- Coordinator: Herdr terminal {coordinator}
- Worktree: {worktree} on {branch}
- Main checkout (ticket repo): {repo}
- Build name (launch owner): {name}
- Base: {base}
- Report: {report}
- Test-session model: {model}

## Goal
<<FILL: Goal>>

## Read first
<<FILL: Read first>>

## Tickets
{tickets}

## Skills
<<FILL: TDD seams and other skills>>

## Decisions already made
<<FILL: Decisions already made>>

## Scope and boundaries
<<FILL: Scope and boundaries>>

## Browser checks
<<FILL: Browser checks>>

## Design
<<FILL: Design>>

## Done when
<<FILL: Done when>>
- After the final commit, record the listed gates for the paths you touched: `(cd {repo_shell} && python3 ~/dev/skills/skills/dispatch/scripts/closeout.py gate {ticket} --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in {worktree}. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
