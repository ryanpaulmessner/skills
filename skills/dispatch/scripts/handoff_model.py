"""Executable specification for one instruction ID, round and decision. No IO.

A submission is the point of no return, not completion. The durable attempt
survives a crash; submitted is external truth observable on lookup. Model a
successful lookup only: while uncertain, supply no reconcile event. The stop
note is for this round and remains binding (no replacement round or resume).
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class State:
    action: str
    phase: str = 'New'
    submitted: bool = False
    stopped: bool = False
    ask: bool = False
    head: str = 'A'
    approval: str = ''


def always(s):
    return True


def blocked(s):
    return s.stopped or (s.action == 'merge' and s.approval != s.head)


def ready(s):
    return not s.submitted and not blocked(s)


def submitted(s):
    return s.submitted


def existing(s):
    return s.ask


# First matching guard wins. * applies in any phase; None keeps the phase.
# Unlisted inputs (including lost notices and duplicate wakes) stutter.
CHECK = ((blocked, 'Paused', ()), (always, 'Acting', ('attempt',)))
ASK = ((existing, None, ('reuse',)), (always, None, ('file',)))
TABLE = {
    # Environment edits are independent of instruction delivery. Either
    # source checks and files the same decision under one checkout lock.
    ('*', 'chat'): ASK,
    ('*', 'coordinator'): ASK,
    ('*', 'stop'): ((always, None, ('hold_round',)),),
    ('*', 'approve'): ((always, None, ('pin',)),),
    ('*', 'new_head'): ((always, None, ('advance',)),),
    ('New', 'save'): ((always, 'Pending', ('notify',)),),
    ('Pending', 'wake'): CHECK,
    ('Pending', 'reconcile'): CHECK,
    # Recheck at submission, serialized with stop and conditional on the
    # pinned head. A previously submitted operation may still finish.
    ('Acting', 'submit'): ((ready, 'Acting', ('action',)),
                           (blocked, 'Paused', ())),
    ('Acting', 'wake'): ((blocked, 'Paused', ()),),
    ('Acting', 'reconcile'): ((blocked, 'Paused', ()),),
    ('Acting', 'crash'): ((always, 'Paused', ()),),
    ('Acting', 'verify'): ((submitted, 'Done', ('evidence',)),),
    ('Paused', 'reconcile'): ((submitted, 'Done', ('lookup', 'evidence')),
                              (ready, 'Pending', ('lookup',))),
}


def step(state, event, table=TABLE):
    rows = table.get((state.phase, event), table.get(('*', event), ()))
    for guard, phase, effects in rows:
        if not guard(state):
            continue
        changes = {'phase': phase or state.phase}
        if effects == ('action',):
            changes['submitted'] = True
            if state.action == 'ask':
                effects = next(result for check, _, result in ASK if check(state))
            else:
                effects = (state.action,)
        if 'file' in effects:
            changes['ask'] = True
        if 'hold_round' in effects:
            changes['stopped'] = True
        if 'pin' in effects:
            changes['approval'] = state.head
        if 'advance' in effects:
            changes['head'] = 'B'
        return replace(state, **changes), effects
    return state, ()
