#!/usr/bin/env python3
"""Prepare a docket build, then start it after the coordinator fills the brief."""

import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


TEMPLATE = Path(__file__).resolve().parents[1] / 'brief-template.md'


def output(*args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def git(tree, *args):
    return output('git', '-C', tree, *args)


def document(ticket, kind):
    flags = ['--next'] if kind in ('brief', 'report') else []
    path = Path(output('docket', 'doc', 'path', kind, ticket, *flags))
    if path.parent != Path.cwd() / 'builds' / ticket or path.resolve() != path:
        raise ValueError(f'unsafe {kind} path: {path}')
    return path


def check_retired(loop, terminals):
    previous = loop.read_text()
    fields = dict(re.findall(r'^- ([^:\n]+): (.+)$', previous, re.M))
    tree = Path(fields['Worktree'])
    terminal = fields.get('Terminal', '').split()
    if (not tree.is_absolute() or os.path.lexists(tree) or loop.stat().st_nlink != 1
            or (terminal and any(row.get('address') == terminal[0] for row in terminals))
            or git('.', 'branch', '--list', '--', fields['Branch'])):
        raise ValueError(f'inspect existing build: {loop}')
    return previous


def main_checkout(tree):
    first = git(tree, 'worktree', 'list', '--porcelain', '-z').split('\0', 1)[0]
    return Path(first.removeprefix('worktree ')).resolve(strict=True)


def check_branch(tree, branch):
    default = subprocess.run(['git', '-C', tree, 'symbolic-ref', '-q', 'refs/remotes/origin/HEAD'],
                             capture_output=True, text=True, check=False)
    if default.returncode not in (0, 1):
        raise ValueError('cannot determine default branch')
    remote = default.stdout.strip().removeprefix('refs/remotes/origin/')
    if not remote and 'origin' in git(tree, 'remote').splitlines():
        url = git(tree, 'remote', 'get-url', 'origin')
        if 'github.com' in url:
            remote = output('gh', 'repo', 'view', '--json', 'defaultBranchRef',
                            '--jq', '.defaultBranchRef.name', cwd=tree)
        else:
            head = git(tree, 'ls-remote', '--symref', 'origin', 'HEAD')
            prefix = 'ref: refs/heads/'
            remote = head.split('\t', 1)[0].removeprefix(prefix) if head.startswith(prefix) else ''
        if not remote:
            raise ValueError('cannot determine remote default branch')
    if branch in ('main', 'master', remote):
        raise ValueError(f'default branch: {branch}')


def check_tree(tree, branch):
    check_branch(tree, branch)
    actual = git(tree, 'branch', '--show-current')
    if not actual:
        raise ValueError('detached HEAD')
    if actual != branch:
        raise ValueError(f'expected branch {branch}, found {actual}')
    if tree == main_checkout(tree) or tree != Path(git(tree, 'rev-parse', '--show-toplevel')):
        raise ValueError('expected a separate worktree root')
    return git(tree, 'rev-parse', 'HEAD')


def available(name, tickets, tree):
    rows = json.loads(output('hc', 'ls', '--all', '--json'))['terminals']
    if not isinstance(rows, list):
        raise ValueError('invalid hc terminal list')
    for row in rows:
        if row.get('name') == name:
            raise ValueError(f'name in use: {name}')
        if row['state'] != 'finished' and Path(row['cwd']).resolve() == tree:
            raise ValueError(f'worktree in use: {tree}')
    terminals = rows
    # hc ls omits labels even in JSON. Ask the core to filter.
    for ticket in tickets:
        rows = json.loads(output('hc', 'ls', '--label', f'ticket={ticket}', '--json'))['terminals']
        if rows != []:
            raise ValueError(f'live or unreadable terminal listing for {ticket}')
    return terminals


def prepare(args):
    repo = Path.cwd()
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', args.name):
        raise ValueError('expected a kebab-case build name')
    target = args.worktree or repo.parent / args.name
    if target.is_symlink():
        raise ValueError(f'symlink worktree target: {target}')
    tree = target.resolve()
    tickets = [args.ticket, *args.also]
    if not all(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket) for ticket in tickets):
        raise ValueError('invalid ticket')
    if len(set(tickets)) != len(tickets):
        raise ValueError('duplicate ticket')
    terminals = available(args.name, tickets, tree)
    loop = document(args.ticket, 'loop')
    previous = check_retired(loop, terminals) if loop.exists() else None
    if not args.self:
        brief = document(args.ticket, 'brief')
        report = document(args.ticket, 'report')
        if brief.exists() or report.exists():
            raise ValueError(f'existing build documents in {loop.parent}; inspect before preparing')
    header, template = TEMPLATE.read_text().split('\n\n', 1)
    model = args.model or header.split(': ', 1)[1]
    if os.environ.get('COORDINATOR_HARNESS') == 'codex':
        model = model.removeprefix('openai-codex/')
    coordinator = os.environ['HC_TERMINAL_ID']
    if any('\n' in str(v) or '\r' in str(v) for v in (tree, repo, model, coordinator, *tickets)):
        raise ValueError('multiline loop field')
    if not args.worktree or not tree.exists():
        check_branch(repo, args.branch)
        if tree.exists() or tree.is_symlink():
            raise ValueError(f'worktree path in use: {tree}')
        git(repo, 'worktree', 'add', '--no-track', '-b', args.branch, tree)
    base = check_tree(tree, args.branch)
    fields = {'Build name': args.name, 'Tickets': ' '.join(tickets), 'Worktree': tree,
              'Branch': args.branch, 'Base SHA': base, 'Coordinator': coordinator}
    if args.self:
        fields['Author'] = 'coordinator'
    else:
        text = template.format(tickets=', '.join(tickets), ticket=args.ticket, coordinator=coordinator,
                               worktree=tree, branch=args.branch, repo=repo, report=report,
                               base=base, name=args.name)
        fields.update({'Model': model, 'Brief': brief, 'Report': report, 'Fix rounds': 0})
    loop.parent.mkdir(parents=True, exist_ok=True)
    with loop.open('r+' if previous is not None else 'x') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if previous is not None:
            if os.fstat(record.fileno()).st_nlink != 1 or record.read() != previous:
                raise ValueError(f'loop changed during prepare: {loop}')
            record.seek(0)
            record.truncate()
        record.write(f'# Loop: {args.ticket}\n\n')
        for key, value in fields.items():
            record.write(f'- {key}: {value}\n')
    if args.self:
        print(tree)
        return
    with brief.open('x') as file:
        file.write(text)
    print(brief)


def note(record, key, value):
    record.write(f'- {key}: {value}\n')
    record.flush()


# Startup has one pending state. Settled states have no outgoing transitions:
# a failed check never sends a second run or a second prompt.
STARTUP = {
    ('pending', 'deadline'): ('unconfirmed', 'diagnose'),
    ('pending', 'not-live'): ('unconfirmed', 'diagnose'),
    ('pending', 'active'): ('confirmed', 'hold'),
    ('pending', 'idle'): ('pending', 'wait'),
}


def step(phase, state, status, turn, expired):
    if expired:
        event = 'deadline'
    elif state != 'live':
        event = 'not-live'
    elif status == 'working' or turn >= 1:
        event = 'active'
    else:
        event = 'idle'
    return STARTUP[phase, event]


def confirm(address, record, deadline):
    phase = 'pending'
    last = None
    while time.monotonic() < deadline:
        row = json.loads(output('hc', 'get', address, '--json', timeout=deadline - time.monotonic()))
        state, turn = row['state'], row.get('turn', 0)
        status = (row.get('status') or {}).get('state')
        evidence = f'state={state} status={status} turn={turn}'
        if evidence != last:
            note(record, 'Startup', evidence)
            last = evidence
        phase, effect = step(phase, state, status, turn, time.monotonic() >= deadline)
        if effect == 'diagnose':
            break
        if effect == 'hold':
            return
        # wait can return immediately for idle agents. Bound both wait and retry rate.
        then = time.monotonic()
        try:
            output('hc', 'wait', address, '--timeout', '1', '--json', timeout=deadline - then)
        except subprocess.TimeoutExpired:
            break
        time.sleep(max(0, min(then + 0.25, deadline) - time.monotonic()))
    raise ValueError(f'startup unconfirmed for {address}: {last}')


@contextmanager
def prepared(ticket):
    loop = document(ticket, 'loop')
    if not loop.exists():
        raise ValueError(f'no build prepared for {ticket}: run launch.py prepare first')
    with loop.open('r+') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if os.fstat(record.fileno()).st_nlink != 1:
            raise ValueError('loop must be a private file')
        fields = dict(re.findall(r'^- ([^:\n]+): (.+)$', record.read(), re.MULTILINE))
        if fields.get('Author') == 'coordinator':
            raise ValueError('coordinator change: no build brief')
        if 'Launch' in fields or 'Terminal' in fields:
            raise ValueError(f'already attempted; inspect {loop}')
        tickets = fields['Tickets'].split()
        if not tickets or tickets[0] != ticket or fields['Coordinator'] != os.environ['HC_TERMINAL_ID']:
            raise ValueError('ticket or coordinator mismatch')
        brief = Path(fields['Brief'])
        if brief.parent != loop.parent or brief.is_symlink():
            raise ValueError('unexpected brief path')
        yield record, fields, brief


def fill(ticket, source):
    with prepared(ticket) as (_, _, brief):
        if not re.fullmatch(r'brief(?:-r[0-9]+)?\.md', brief.name):
            raise ValueError('unexpected brief path')
        marker = re.compile(r'^<<FILL: (.+?)>>(\r?\n|\Z)', re.MULTILINE)
        text = brief.read_bytes().decode()
        blanks = {match[1] for match in marker.finditer(text)}
        if not blanks:
            raise ValueError(f'no blanks in {brief}')
        parts = re.split(r'^## ([^\r\n]+)\r?\n?', source.read_bytes().decode(), flags=re.MULTILINE)
        sections = {}
        errors = []
        if parts[0].strip():
            errors.append('expected ## <blank name> before text')
        for name, body in zip(parts[1::2], parts[2::2]):
            if name in sections:
                errors.append(f'duplicate: {name}')
            sections[name] = body
        missing = [key for key in blanks if not sections.get(key, '').strip()]
        unknown = sections.keys() - blanks
        if missing:
            errors.append('missing: ' + ', '.join(sorted(missing)))
        if unknown:
            errors.append('unknown: ' + ', '.join(sorted(unknown)))
        if errors:
            raise ValueError('; '.join(errors))
        def substitute(match):
            body = sections[match[1]]
            return body if body.endswith('\n') else body + match[2]

        filled = marker.sub(substitute, text)
        with tempfile.TemporaryDirectory(dir=brief.parent) as temp:
            replacement = Path(temp) / brief.name
            replacement.write_text(filled)
            replacement.chmod(brief.stat().st_mode & 0o777)
            replacement.replace(brief)
        print(f'filled {brief}')


def start(ticket):
    with prepared(ticket) as (record, fields, brief):
        name = fields['Build name']
        tickets = fields['Tickets'].split()
        text = brief.read_text()
        if not text.strip() or '<<FILL:' in text:
            raise ValueError(f'fill all slots in {brief}')
        tree = Path(fields['Worktree'])
        if check_tree(tree, fields['Branch']) != fields['Base SHA']:
            raise ValueError('worktree HEAD changed since prepare')
        available(name, tickets, tree)
        capacity = json.loads(output('docket', 'capacity', '--json'))
        if type(capacity['running']) is not int or capacity['running'] < 0:
            raise ValueError('Herdr unreadable; cannot check capacity')
        ready = json.loads(output('docket', 'ready', '--go', '--json'))
        pickups = [row['pickup'] for row in ready if row['id'] == ticket]
        if 'held' in pickups:
            raise ValueError(f'{ticket} is held; review before running docket release {ticket}')
        if pickups != ['unclaimed']:
            raise ValueError(f'{ticket} not unclaimed in docket ready --go')
        if not isinstance(capacity['next'], list) or ticket not in capacity['next']:
            raise ValueError(f'{ticket} not in docket capacity next')

        agent = ['pi', '--model', fields['Model']]
        if os.environ.get('COORDINATOR_HARNESS') == 'codex':
            # The report and ticket edits go to the main checkout, outside the worktree.
            agent = [Path(__file__).resolve().with_name('codex-docket'), '--model', fields['Model'],
                     '--add-dir', Path.cwd()]
        # Even a failed hc run can leave a live terminal. Never retry automatically.
        command = ['hc', 'run', '--bg', '--outlive-parent', '--json', '--name', name,
                   '--cwd', tree, '--label', f'ticket={ticket}', '--label', f'herdr.space={name}',
                   '--', 'env', f'DEVSERVE_OWNER={name}', *agent,
                   f'Read {brief} and do what it says.']
        note(record, 'Launch', 'attempted')
        deadline = time.monotonic() + 60
        try:
            address = json.loads(output(*command, timeout=60))['address']
            if not isinstance(address, str) or not address.strip():
                raise ValueError('missing hc run address')
            note(record, 'Terminal', address)
            print(address, flush=True)
            confirm(address, record, deadline)
            for other in tickets[1:]:
                output('docket', 'hold', other, '--reason', f'Built in the same build as {ticket}',
                       '--waits-on', ticket)
                note(record, 'Held', other)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
            note(record, 'Check launch', exc)
            print(f'launch: {exc}; inspect {loop}, do not relaunch', file=sys.stderr)
            return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    prep = commands.add_parser('prepare')
    prep.add_argument('--name', required=True)
    prep.add_argument('--branch', required=True)
    prep.add_argument('--also', nargs='+', action='extend', default=[])
    prep.add_argument('--worktree', type=Path)
    prep.add_argument('--model')
    prep.add_argument('--self', action='store_true')
    fill_cmd = commands.add_parser('fill')
    fill_cmd.add_argument('--from', dest='source', required=True, type=Path)
    for command in (prep, fill_cmd, commands.add_parser('start')):
        command.add_argument('ticket')
    args = parser.parse_args()
    if Path.cwd() != main_checkout(Path.cwd()):
        raise ValueError('run from the ticket repo main checkout')
    if not os.environ.get('HC_TERMINAL_ID'):
        raise ValueError('run from the coordinator terminal')
    if args.command == 'prepare':
        prepare(args)
    elif args.command == 'fill':
        fill(args.ticket, args.source)
    else:
        return start(args.ticket)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        print(f'launch: {exc}', file=sys.stderr)
        sys.exit(2)
