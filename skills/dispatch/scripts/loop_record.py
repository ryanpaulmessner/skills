"""Read the latest value of each field in a dispatch loop.md record."""
import re

from docket_query import query


LABELS = ('Build name', 'Worktree', 'Branch', 'Base SHA', 'Coordinator', 'Author', 'Model',
          'Brief', 'Report', 'Round HEAD', 'Previous terminal', 'Terminal', 'Retiring design tip')


def read(ticket, text):
    data = query('doc', 'show', 'loop', ticket)
    if data is None or 'state' not in data:
        # Legacy docket: parse the locked snapshot, including repeated Design lines.
        result = fields(text)
        phase = 'launched' if 'Launch' in result or 'Terminal' in result else 'prepared'
        result['State'] = 'round ' + phase if 'Round HEAD' in result else phase
        result['Design'] = re.findall(r'^- Design: *(.*)$', text, re.M)
        return result

    if data['ticket'] != ticket or not data['state']:
        raise ValueError(f'invalid build record for {ticket}')
    for key in ('tickets', 'design'):
        if not isinstance(data[key], list) or not all(isinstance(v, str) for v in data[key]):
            raise ValueError(f'invalid loop {key}')
    result = {'Tickets': ' '.join(data['tickets']), 'Design': data['design'], 'State': data['state']}
    for label in LABELS:
        value = data.get(label.lower().replace(' ', '_'))
        if value is not None:
            if not isinstance(value, str):
                raise ValueError(f'invalid loop {label}')
            result[label] = value
    if data.get('fix_rounds') is not None:
        result['Fix rounds'] = str(data['fix_rounds'])
    return result


def fields(text):
    return dict(re.findall(r'^- ([\w ]+): (.+)$', text, re.M))
