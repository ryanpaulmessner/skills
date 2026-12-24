#!/usr/bin/env python3
"""Read owner instructions and coordinator outcomes in ticket note order.

status <id>: show one instruction's status and evidence.
status <ticket> --json: read all instructions in the order they were recorded.
Each row has id, kind, status, round (string), terminal, order (zero-based
index of the latest instruction note), created_order (index of the creation
note in the same numbering), and binding (boolean).
Round, terminal and binding are null for non-stops. A ticket with no
instructions returns [].
abandon-outcome <ticket> <question-id>: record verified retirement for a
still-pending typed abandonment. Returns the handled Docket row as JSON.
"""
import argparse
from dataclasses import dataclass, replace
import fcntl
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ask import checkout_lock, docket
from docket_query import unique_keys
from handoff_model import State, always, step
import loop_record

NOTE = re.compile(r'^- \d{4}-\d\d-\d\d [^:\n]+: \[instruction ([\w-]+)'
                  r'(?: stop round (\d+) terminal (t[a-zA-Z0-9]+)| (seen|acting|paused|done))?'
                  r'\] (.+)$', re.M)
ERRORS = (OSError, ValueError, KeyError, IndexError, TypeError, subprocess.SubprocessError)
OUTCOME_TABLE = {
    ('Done', 'done'): ((always, 'Done', ('complete_release',)),),
}


@dataclass
class Instruction:
    ticket: str
    id: str
    round: str
    address: str
    text: str
    created_order: int
    status: str = 'recorded'
    evidence: str = ''
    order: int = 0

    @property
    def kind(self):
        if self.address:
            return 'stop'
        return 'resume' if self.text == resume_text(self.ticket) else 'ordinary'

    def state(self):
        phase = {'recorded': 'Pending', 'seen': 'Pending', 'acting': 'Acting',
                 'paused': 'Paused', 'done': 'Done'}[self.status]
        return State('stop' if self.address else 'ordinary', phase)


def command(*args):
    return subprocess.check_output(args, text=True, timeout=30).strip()


def loop_path(ticket):
    path = Path(command('docket', 'doc', 'path', 'loop', ticket))
    if path != Path.cwd()/'builds'/ticket/'loop.md' or path.resolve() != path:
        raise ValueError('unsafe loop path; run from the main checkout')
    if path.exists() and path.stat().st_nlink != 1:
        raise ValueError('loop must be a private file')
    return path


def notes(ticket):
    result = {}
    for order, match in enumerate(NOTE.finditer(ticket['body'])):
        key, number, address, status, text = match.groups()
        if status:
            item = result[key]
            item.status, item.evidence, item.order = status, text, order
        elif key in result:
            raise ValueError('duplicate instruction id')
        else:
            result[key] = Instruction(ticket['id'], key, number, address, text,
                                      created_order=order, order=order)
    return result


def instruction_groups(key=None):
    for ticket in docket('ls'):
        if key and key not in ticket['body']:
            continue
        items = list(notes(ticket).values())
        if key is None and ticket['status'] == 'closed':
            items = [item for item in items if not item.address]  # No build is left to stop.
        yield items


def pending_instructions():
    pending = []
    for items in instruction_groups():
        pending.extend(dict(id=i.id, ticket=i.ticket, kind=i.kind) for i in items if i.status != 'done')
    return pending


def nonempty_text(value):
    return isinstance(value, str) and bool(value.strip())


def pending_abandons(ticket=None):
    args = ['docket', 'instruction', 'list', *([ticket] if ticket is not None else []), '--json']
    result = subprocess.run(args, capture_output=True, text=True, timeout=30)
    unknown_instruction = r"^error: unknown command (?:'instruction'|instruction)(?:\.|[ \t\n]|$)"
    if result.returncode == 2 and re.match(unknown_instruction, result.stderr):
        return []  # Docket predates typed instructions.
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"{' '.join(args)} exited {result.returncode}")
    rows = json.loads(result.stdout, object_pairs_hook=unique_keys)
    if not isinstance(rows, list):
        raise ValueError('invalid docket instruction list')
    pending = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not nonempty_text(row.get('kind')):
            raise ValueError('invalid docket instruction row')
        if row['kind'] != 'abandon':
            continue
        build = row.get('build')
        if (not all(nonempty_text(row.get(k)) for k in ('id', 'ticket', 'reason', 'acceptance'))
                or not re.fullmatch(r'[a-zA-Z0-9][\w.-]*', row['ticket'])
                or row.get('state') not in ('pending', 'stale', 'handled')
                or not isinstance(build, dict) or not nonempty_text(build.get('brief'))
                or not Path(build['brief']).is_absolute() or not nonempty_text(build.get('terminal'))
                or row['id'] in seen or (ticket is not None and row['ticket'] != ticket)):
            raise ValueError('invalid docket abandonment row')
        seen.add(row['id'])
        if row['state'] == 'pending' and matches_abandon_build(row['ticket'], build):
            pending.append(row)
    return pending


def matches_abandon_build(ticket, build):
    loop = Path.cwd() / 'builds' / ticket / 'loop.md'
    if loop.resolve() != loop:
        raise ValueError(f'unsafe loop path for {ticket}')
    try:
        fields = loop_record.fields(loop.read_text())
    except FileNotFoundError:
        return False  # The build is no longer current.
    brief = Path(fields.get('Brief', '')).expanduser()
    terminal = fields.get('Terminal', '').split()
    return str(brief) == build['brief'] and terminal[:1] == [build['terminal']]


def show(ticket):
    row = docket('show', ticket)
    if row['id'] != ticket:
        raise ValueError('wrong ticket')
    return row


def resume_text(ticket):
    return f'resume {ticket}'


def stop_reason(item):
    return (f"Stopped on the owner's instruction {item.id}; "
            f'to continue, say "{resume_text(item.ticket)}" in chat')


def binding_stops(items):
    # Per dispatch, only an explicit resume may be completed after a stop.
    for index, item in enumerate(items):
        if not item.address:
            continue
        if item.status == 'done' and any(not later.address and later.status == 'done'
                                         and later.order > item.order for later in items[index+1:]):
            continue
        yield item


def ticket_status(ticket):
    items = list(notes(show(ticket)).values())
    binding = {item.id for item in binding_stops(items)}
    return [dict(id=item.id, kind=item.kind, status=item.status, round=item.round,
                 terminal=item.address, order=item.order, created_order=item.created_order,
                 binding=item.id in binding if item.address else None) for item in items]


def check_stops(tickets):
    """Called inside checkout_lock just before submission, never around a gate."""
    for ticket in tickets:
        state = State('dispatch', 'Acting')
        items = list(notes(show(ticket)).values())
        for item in binding_stops(items):
            state, _ = step(state, 'stop')
            break
        _, effects = step(state, 'submit')
        if 'dispatch' not in effects:
            raise ValueError(f'{ticket}: stop {item.id} blocks submission until done and resumed')


def terminal(label, value, cwd):
    rows = json.loads(command('hc', 'ls', '--label', f'{label}={value}', '--json'))['terminals']
    if any(r['state'] not in ('live', 'finished') for r in rows):
        raise ValueError('incomplete terminal list')
    live = [r for r in rows if r['state'] == 'live' and (label == 'ticket' or
            ('/' not in r['address'] and Path(r['cwd']).resolve() == cwd))]
    if label == 'ticket' and live:
        chats = json.loads(command('hc', 'ls', '--label', 'role=issue-chat', '--json'))['terminals']
        addresses = {row['address'] for row in chats}
        live = [row for row in live if row['address'] not in addresses]
    if len(live) != 1 or not re.fullmatch('t[a-zA-Z0-9]+', live[0]['address']):
        raise ValueError(f'expected one live local {label}={value}')
    address = live[0]['address']
    row = json.loads(command('hc', 'get', address, '--json'))
    if (row['address'] != address or row['state'] != 'live' or row['labels'][label] != value
            or row['labels'].get('role') == 'issue-chat'
            or 'scratch' in row['labels'] or (label == 'role' and 'ticket' in row['labels'])
            or not Path(row['cwd']).is_absolute() or Path(row['cwd']).resolve(strict=True) != cwd):
        raise ValueError(f'cannot verify {address} in {cwd}')
    return address


def target(ticket, text):
    fields = loop_record.fields(text)
    tree = Path(os.path.expanduser(fields['Worktree']))
    if (not tree.is_absolute() or tree == Path.cwd() or fields['Tickets'].split()[0] != ticket):
        raise ValueError('wrong build loop')
    address = terminal('ticket', ticket, tree)
    if fields['Terminal'].split()[0] != address:
        raise ValueError('loop terminal differs from live build')
    return str(int(fields['Fix rounds']) + 1), address


def new(args):
    ticket, key = args.ticket, secrets.token_hex(6)
    with checkout_lock():
        suffix = ''
        if args.stop:
            try:
                number, address = target(ticket, loop_path(ticket).read_text())
            except ERRORS as exc:
                raise ValueError(f'file one clarifying question: {exc}') from exc
            suffix = f' stop round {number} terminal {address}'
        text = one_line(args.text)
        note = f'[instruction {key}{suffix}] {text}'
        command('docket', 'note', ticket, note)
        saved = notes(show(ticket))[key]
        if saved.text != text or (args.stop and (saved.round, saved.address) != (number, address)):
            raise ValueError('note readback mismatch')
        _, effects = step(State('stop' if args.stop else 'ordinary'), 'save')
        print('recorded', key, flush=True)
    if 'notify' in effects:
        try:
            address = terminal('role', 'coordinator', Path.cwd())
            command('hc', 'send', address, f'[instruction {key}] {ticket}')
        except ERRORS as exc:
            print(f'wake failed: {exc}; reconcile with pending')


def one_line(text):
    value = ' '.join(text.splitlines()).strip()
    if not value:
        raise ValueError('empty text or evidence')
    return value


def record(item, status, evidence):
    evidence = one_line(evidence)
    command('docket', 'note', item.ticket, f'[instruction {item.id} {status}] {evidence}')
    saved = notes(show(item.ticket))[item.id]
    if saved.order <= item.order or (saved.status, saved.evidence) != (status, evidence):
        raise ValueError(f'{item.id}: {status} note readback mismatch')
    return saved


def release_resumed(instructions, saved):
    current = [saved if item.id == saved.id else item for item in instructions.values()]
    at_completion = [item for item in current if item.order <= saved.order]
    before_completion = [item for item in at_completion if item.id != saved.id]
    stops = list(binding_stops(before_completion))
    if not stops or any(binding_stops(at_completion)) or any(binding_stops(current)):
        return
    holds = docket('hold', '--list')
    if not isinstance(holds, dict):
        raise ValueError('invalid docket hold list')
    hold = holds.get(saved.ticket)
    if hold and any(hold['waits_on'] == f'instruction:{s.id}' for s in stops):
        command('docket', 'release', saved.ticket)


def outcome(args):
    with checkout_lock():
        instructions = notes(show(args.ticket))
        item = instructions[args.id]
        status, evidence = args.status, one_line(args.evidence)
        state = item.state()
        if item.address and status != 'seen' and state.phase != 'Paused':
            raise ValueError('use stop for a stop instruction')
        _, outcome_effects = step(state, status, OUTCOME_TABLE)
        if 'complete_release' in outcome_effects:
            if not item.address:
                release_resumed(instructions, item)
            print(status, item.id)
            return
        if state.phase == 'Paused':
            if not evidence.lower().startswith('lookup ') or status not in ('seen', 'done'):
                raise ValueError('reconcile with lookup evidence before retry or completion')
            state, effects = step(replace(state, submitted=status == 'done'), 'reconcile')
            valid = 'lookup' in effects
        elif status == 'seen':
            valid = item.status == 'recorded'  # acknowledgement only, still Pending
        elif status == 'acting':
            state, effects = step(state, 'reconcile' if item.status == 'seen' else 'wake')
            valid = 'attempt' in effects
        elif status == 'paused':
            state, _ = step(state, 'crash')
            valid = state.phase == 'Paused'
        else:
            # Ordinary work is external. The coordinator attests submission and
            # verification with evidence, not with the wake or attempt itself.
            state, _ = step(state, 'submit')
            state, effects = step(state, 'verify')
            valid = 'evidence' in effects
        if not valid:
            raise ValueError(f'illegal transition {item.status} -> {status}')
        saved = record(item, status, evidence)
        if status == 'done' and not item.address:
            release_resumed(instructions, saved)
        print(status, item.id)


def abandon_outcome(args):
    rows = pending_abandons(args.ticket)
    row = next((row for row in rows if row['id'] == args.id and row['acceptance'] == args.acceptance), None)
    if row is None:
        raise ValueError(f'{args.id}: no matching pending abandonment for the current build and acceptance')
    saved = docket('instruction', 'outcome', args.id, '--acceptance', args.acceptance,
                   '--detail', args.detail)
    if saved != dict(row, state='handled'):
        raise ValueError(f'{args.id}: abandonment outcome readback mismatch')
    print(json.dumps(saved))


def stop(args):
    with checkout_lock():
        item = notes(show(args.ticket))[args.id]
        if not item.address:
            raise ValueError('not a stop')
        state = item.state()
        state, effects = step(state, 'wake')
        if 'attempt' not in effects:
            if state.phase == 'Acting':
                # The prior exclusive handler exited before recording a result.
                state, _ = step(state, 'crash')
                item = record(item, state.phase.lower(), f'{item.address}: uncertain interrupt; lookup required')
            print(item.status, item.id)
            return
        item = record(item, state.phase.lower(), f'checking {item.address}')
        observed = item.address
        try:
            with loop_path(item.ticket).open() as loop:
                # Never wait on a launch that is itself waiting for checkout_lock.
                fcntl.flock(loop, fcntl.LOCK_SH | fcntl.LOCK_NB)
                if target(item.ticket, loop.read()) != (item.round, item.address):
                    raise ValueError('round or address changed')
                state, effects = step(state, 'submit')
                if 'stop' not in effects:
                    raise ValueError('submission blocked')
                command('hc', 'interrupt', item.address)
            row = json.loads(command('hc', 'get', item.address, '--json'))
            status = row.get('status')
            if isinstance(status, dict):
                status = status.get('state')
            observed += f" state={row['state']} status={status}"
            if row['address'] != item.address:
                raise ValueError('wrong address after interrupt')
            command('docket', 'hold', item.ticket, '--waits-on', f'instruction:{item.id}',
                    '--reason', stop_reason(item))
            observed += ' held'
            if row['state'] != 'finished' and status not in ('idle', 'done'):
                raise ValueError('stop not confirmed')
        except ERRORS as exc:
            state, _ = step(state, 'crash')
            record(item, state.phase.lower(), f'{observed}: {exc}')
            raise
        state, effects = step(state, 'verify')
        if 'evidence' in effects:
            record(item, state.phase.lower(), observed)
            print('done', item.id, observed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('new')
    create.add_argument('ticket')
    create.add_argument('--text', required=True)
    create.add_argument('--stop', action='store_true')
    commands.add_parser('pending').add_argument('--json', action='store_true')
    status = commands.add_parser('status')
    status.add_argument('id', metavar='ID_OR_TICKET')
    status.add_argument('--json', action='store_true', help='list all instructions for a ticket')
    record = commands.add_parser('outcome')
    for sub in (record, commands.add_parser('stop')):
        sub.add_argument('ticket')
        sub.add_argument('id')
    record.add_argument('status', choices=('seen', 'acting', 'paused', 'done'))
    record.add_argument('--evidence', required=True)
    abandon = commands.add_parser('abandon-outcome', help='record a verified typed abandonment outcome')
    abandon.add_argument('ticket')
    abandon.add_argument('id', metavar='QUESTION_ID')
    abandon.add_argument('--acceptance', required=True)
    abandon.add_argument('--detail', required=True)
    args = parser.parse_args()
    try:
        if args.command == 'pending':
            rows = pending_instructions()
            if args.json:
                print(json.dumps(rows))
            else:
                for row in rows:
                    print(row['ticket'], row['id'], row['kind'])
        elif args.command == 'status' and args.json:
            print(json.dumps(ticket_status(args.id)))
        elif args.command == 'status':
            item, = (i for group in instruction_groups(args.id) for i in group if i.id == args.id)
            print(item.status, item.id, item.ticket, item.evidence or item.address or '')
        else:
            {'new': new, 'outcome': outcome, 'stop': stop, 'abandon-outcome': abandon_outcome}[args.command](args)
    except ERRORS as exc:
        parser.exit(2, ('unsaved: ' if args.command == 'new' else 'refused: ') + str(exc) + '\n')


if __name__ == '__main__':
    main()
