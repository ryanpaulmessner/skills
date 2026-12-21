"""Read the latest value of each field in a dispatch loop.md record."""
import os
import re

from docket_query import query


LABELS = ('Build name', 'Worktree', 'Branch', 'Base SHA', 'Coordinator', 'Author', 'Model',
          'Brief', 'Report', 'Round HEAD', 'Previous terminal', 'Terminal', 'Retiring design tip')


def read(ticket, text):
    result = read_record(ticket, text)
    for key in ('Worktree', 'Report', 'Brief'):
        if result.get(key, '').startswith('~/'):
            result[key] = os.path.expanduser(result[key])
    return result


def read_record(ticket, text):
    try:
        data = query('doc', 'show', 'loop', ticket)
    except ValueError as error:
        # docket appends Usage:/Try: to every exit-2 failure, including loop.md parse errors.
        lines = [line for line in str(error).splitlines()
                 if not line.startswith(('Usage:', 'Try:'))]
        raise ValueError('\n'.join(lines) or str(error)) from None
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
    return apply_restarts(result, text)


def fields(text):
    return apply_restarts(dict(re.findall(r'^- ([\w ]+): (.+)$', text, re.M)), text)


def apply_restarts(result, text):
    # Docket rejects duplicate Model, Launch and Terminal fields. The model
    # carries into later rounds; only the active attempt owns a terminal.
    models = re.findall(r'^- (?:Restart|Round) model: (.+)$', text, re.M)
    if models:
        result['Model'] = models[-1]
    current = text.rpartition('\n- Round HEAD: ')[2]
    _, restart, attempt = current.rpartition('\n- Restart: ')
    if restart:
        result.pop('Terminal', None)  # hc run may fail before returning an address
        terminal = re.search(r'^- Restart terminal: (.+)$', attempt, re.M)
        if terminal:
            result['Terminal'] = terminal[1]
    return result
