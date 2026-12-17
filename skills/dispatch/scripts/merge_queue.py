"""One approved build at a time. Only a passing trial advances the cumulative base."""
from datetime import datetime
import re


# (state, event) -> next state, effects. The coordinator, not this machine, merges.
QUEUE = {
    ('open', 'own'): ('candidate', ('verify',)),
    ('open', 'handed-over'): ('candidate', ('verify',)),
    ('open', 'not-handed-over'): ('waiting', ()),
    ('candidate', 'approved'): ('queued', ('order',)),
    ('candidate', 'unapproved'): ('waiting', ()),
    ('queued', 'list'): ('listed', ('pin',)),
    ('queued', 'gate'): ('checking', ('trial',)),
    ('checking', 'pass'): ('ready', ('advance', 'command')),
    ('checking', 'fail'): ('returned', ('note', 'notify')),
}


def step(state, event):
    return QUEUE.get((state, event), ('invalid', ()))


def parse_approved_at(url, at):
    # Keep Jiff's nanoseconds: datetime alone truncates simultaneous approvals.
    try:
        match = re.fullmatch(r'(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?(Z|[+-]\d\d:[0-5]\d)', at, re.ASCII)
        if not match:
            raise ValueError('expected RFC3339')
        instant = datetime.fromisoformat(match[1] + match[3].replace('Z', '+00:00'))
        return instant, (match[2] or '').ljust(9, '0')
    except (ValueError, TypeError) as exc:
        raise ValueError(f'{url}: missing or invalid approved_at; expected RFC 3339') from exc
