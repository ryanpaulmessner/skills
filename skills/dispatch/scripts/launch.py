#!/usr/bin/env python3
"""Prepare a docket build, then start it after the coordinator fills the brief."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import time

# Isolated Python omits the script directory from the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loop_record
import docket_query


SYNC = runpy.run_path(str(Path(__file__).resolve().with_name('sync-main.py')))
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


def check_retired(ticket, loop, terminals):
    previous = loop.read_text()
    fields = loop_record.read(ticket, previous)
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
    checkout = main_checkout(tree)
    names = SYNC['branches'](checkout)
    if names:
        default, work = names
        if branch in ('main', 'master', default):
            raise ValueError(f'default branch: {branch}')
        if branch == work:
            raise ValueError(f'work branch: {branch}')
        return SYNC['remote_tip'](work, checkout) if work != default else 'HEAD'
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
    return 'HEAD'


def check_tree(tree, branch):
    actual = git(tree, 'branch', '--show-current')
    if not actual:
        raise ValueError('detached HEAD')
    if actual != branch:
        raise ValueError(f'expected branch {branch}, found {actual}')
    if tree == main_checkout(tree) or tree != Path(git(tree, 'rev-parse', '--show-toplevel')):
        raise ValueError('expected a separate worktree root')
    return git(tree, 'rev-parse', 'HEAD')


def available(name, tickets, tree, *, previous=None):
    rows = json.loads(output('hc', 'ls', '--all', '--json'))['terminals']
    if not isinstance(rows, list):
        raise ValueError('invalid hc terminal list')
    if previous and not re.fullmatch(r't[0-9a-z]+', previous):
        raise ValueError('invalid previous terminal')
    live = None
    for row in rows:
        if previous and row['address'] == previous:
            if row['state'] == 'finished':
                continue
            if (row['state'] != 'live' or row.get('name') != name
                    or Path(row['cwd']).resolve() != tree):
                raise ValueError(f'inspect recorded terminal: hc get {previous}')
            live = previous
            continue
        if row.get('name') == name:
            raise ValueError(f'name in use: {name}')
        if row['state'] != 'finished' and Path(row['cwd']).resolve() == tree:
            raise ValueError(f'worktree in use: {tree}')
    terminals = rows
    # hc ls omits labels even in JSON. Ask the core to filter.
    for ticket in tickets:
        rows = json.loads(output('hc', 'ls', '--label', f'ticket={ticket}', '--json'))['terminals']
        expected = [live] if live and ticket == tickets[0] else []
        if not isinstance(rows, list) or [row['address'] for row in rows] != expected:
            raise ValueError(f'live or unreadable terminal listing for {ticket}')
    return terminals, live


def idle_turn(address):
    row = json.loads(output('hc', 'get', address, '--json'))
    status = (row.get('status') or {}).get('state')
    if status == 'working':
        raise ValueError(f'build {address} is mid-turn')
    if row['state'] != 'live' or status not in ('idle', 'done'):
        raise ValueError(f'inspect recorded terminal: hc get {address}')
    turn = row.get('turn', 0)
    if type(turn) is not int or turn < 0:
        raise ValueError(f'invalid turn: hc get {address}')
    return turn


NO_DESIGN = 'None: nothing a user sees changes.'
DESIGN_ROUND = 'Design round: mockups only'
DESIGN_FORM = 'TICKET QUESTION PROPOSAL OPTION'


def design_error(reason):
    raise ValueError(f'Design: {reason}; the owner must pick a pictured option on the design question')


def verified(line):
    code, verdict = docket_query.result('pull', 'verify-design', line, allowed=(0, 1))
    if verdict is None:
        return False  # Legacy docket.
    gaps = verdict.get('gaps')
    if type(verdict.get('version')) is not int or verdict['version'] != 1 or not isinstance(gaps, list):
        design_error('invalid verify-design result')
    if gaps:
        design_error('; '.join(f"{gap['subject']}: {gap['reason']} {gap['item']}" for gap in gaps))
    if code or verdict.get('complete') is not True:
        design_error('incomplete verify-design result')
    return True


def check_approval(lines, tickets, *, launching=False, records=True):
    """Read live ticket marks and docket's derived verdict, never question history."""
    def read(*args):
        try:
            result = json.loads(output('docket', *args, '--json', stderr=subprocess.PIPE))
        except (OSError, subprocess.SubprocessError, ValueError):
            design_error(f'cannot read {args[-1]}')
        if not isinstance(result, dict) or result.get('id') != args[-1]:
            design_error(f'expected record for {args[-1]}')
        return result

    requests = {}
    mockups = launching and lines == [DESIGN_ROUND]
    if not mockups and lines not in ([NO_DESIGN], [NO_DESIGN.rstrip('.')]):
        for line in lines:
            match = re.fullmatch(r'([\w.-]+) ([\w][\w.-]*) ([0-9a-f]{64}) (\S(?:.*\S)?)', line)
            if not match or match[1] in requests or match[1] not in tickets or len(line.splitlines()) != 1:
                design_error(f'expected "{NO_DESIGN}" or one {DESIGN_FORM} per design ticket')
            requests[match[1]] = match.groups()[1:]
    approved = {}
    for ticket in tickets:
        labels = read('show', ticket).get('labels')
        if not isinstance(labels, list) or not all(isinstance(label, str) for label in labels):
            design_error(f'unreadable labels for {ticket}')
        if mockups:
            if 'design' not in labels:
                raise ValueError(f'{ticket}: a design round requires the design label')
            continue
        if ('design' in labels) != (ticket in requests):
            design_error(f'{ticket}: design label and {DESIGN_FORM} must agree')
        if ticket not in requests:
            continue
        question, proposal, option = requests[ticket]
        if verified(f'{ticket} {question} {proposal} {option}'):
            # Only publication needs the picked question's changes and images.
            approved[ticket] = read('question', 'show', question) if records else None
            continue
        # Legacy docket: compare the pick to the question record directly.
        record = read('question', 'show', question)
        expected = dict(ticket=ticket, kind='design', status='answered', answer={'pick': [option]},
                        proposal=proposal, approved_option=option)
        if record.get('design_approved') is not True or any(record.get(k) != v for k, v in expected.items()):
            design_error(f'{ticket}: no matching current approval on {question}')
        approved[ticket] = record
    return approved


def brief_design(text):
    sections = re.findall(r'^## Design\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    if len(sections) != 1 or not sections[0].strip():
        design_error('expected one filled ## Design section')
    return sections[0].strip().splitlines()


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
    if args.self:
        if not args.design:
            design_error(f'--self requires --design none, --design round or --design "{DESIGN_FORM}"')
        design = [{'none': NO_DESIGN, 'round': DESIGN_ROUND}.get(line, line) for line in args.design]
        check_approval(design, tickets, launching=True, records=False)
    elif args.design is not None:
        raise ValueError('--design is for --self; fill ## Design in the brief')
    terminals, _ = available(args.name, tickets, tree)
    loop = document(args.ticket, 'loop')
    previous = check_retired(args.ticket, loop, terminals) if loop.exists() else None
    if not args.self or design == [DESIGN_ROUND]:
        report = document(args.ticket, 'report')
        if report.exists():
            raise ValueError(f'existing report: {report}')
    if not args.self:
        brief = document(args.ticket, 'brief')
        if brief.exists():
            raise ValueError(f'existing build documents in {loop.parent}; inspect before preparing')
    header, template = TEMPLATE.read_text().split('\n\n', 1)
    model = args.model or header.split(': ', 1)[1]
    if os.environ.get('COORDINATOR_HARNESS') == 'codex':
        model = model.removeprefix('openai-codex/')
    coordinator = os.environ['HC_TERMINAL_ID']
    if any('\n' in str(v) or '\r' in str(v) for v in (tree, repo, model, coordinator, *tickets)):
        raise ValueError('multiline loop field')
    if not args.worktree or not tree.exists():
        start_point = check_branch(repo, args.branch)
        if tree.exists() or tree.is_symlink():
            raise ValueError(f'worktree path in use: {tree}')
        git(repo, 'worktree', 'add', '--no-track', '-b', args.branch, tree, start_point)
    else:
        check_branch(tree, args.branch)
    base = check_tree(tree, args.branch)
    fields = {'Build name': args.name, 'Tickets': ' '.join(tickets), 'Worktree': tree,
              'Branch': args.branch, 'Base SHA': base, 'Coordinator': coordinator}
    if args.self:
        fields['Author'] = 'coordinator'
        if design == [DESIGN_ROUND]:
            fields['Report'] = report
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
            for line in design:
                note(record, 'Design', line)
    if args.self:
        print(tree)
        return
    with brief.open('x') as file:
        file.write(text)
    print(brief)


def note(record, key, value):
    record.write(f'- {key}: {value}\n')
    record.flush()


def record_design(ticket, lines):
    """Give an unretired build the owner's pick when its ticket turned out to need a design.

    Publication reads the loop's Design lines, so this is their only writer after launch
    and runs the launch check first. It can add or change a pick, never drop one.
    """
    loop = document(ticket, 'loop')
    if not loop.exists():
        raise ValueError(f'no build recorded for {ticket}')
    with loop.open('r+') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        text = record.read()
        fields = loop_record.read(ticket, text)
        if os.fstat(record.fileno()).st_nlink != 1 or fields.get('Tickets', '').split()[:1] != [ticket]:
            raise ValueError(f'inspect existing build: {loop}')
        if not os.path.lexists(fields['Worktree']):
            raise ValueError(f'{ticket}: build is retired; prepare a new one with its design')
        old = fields['Design']
        if old == [DESIGN_ROUND]:
            raise ValueError(f'{ticket}: a design round never takes a pick; retire it and launch the change')
        if not old:
            raise ValueError(f'{ticket}: not launched yet; put the pick under ## Design in its brief')
        if any(line in (NO_DESIGN, NO_DESIGN.rstrip('.'), DESIGN_ROUND, 'none', 'round') for line in lines):
            design_error(f'expected one {DESIGN_FORM} per design ticket; a build cannot drop its design')
        check_approval(lines, fields['Tickets'].split(), records=False)
        if old == lines:
            return
        replace_design(record, text, old, lines)


def rewrite(record, text):
    # One write under the loop lock, then cut any tail of the old record.
    record.seek(0)
    record.write(text)
    record.truncate()
    record.flush()


def replace_design(record, text, old, lines):
    kept = re.sub(r'^- Design: .*\n?', '', text, flags=re.M)
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    added = [f'- Design: {line}\n' for line in lines]
    added.append(f'- Design replaced: {" | ".join(old)} at {stamp}\n')
    rewrite(record, kept + ''.join(added))


# Recheck ownership at both round and start; a build can exit between them.
LIFECYCLE = {
    ('prepared', 'fill'): ('prepared', 'fill'),
    ('prepared', 'start'): ('launched', 'launch'),
    ('launched', 'round'): ('checking round', 'check terminal'),
    ('round launched', 'round'): ('checking round', 'check terminal'),
    ('checking round', 'live'): ('round prepared', 'write round'),
    ('checking round', 'gone'): ('round prepared', 'write round'),
    ('round prepared', 'fill'): ('round prepared', 'fill'),
    ('round prepared', 'start'): ('checking start', 'resume'),
    ('checking start', 'live'): ('round launched', 'send'),
    ('checking start', 'gone'): ('round launched', 'launch'),
}


def lifecycle_step(phase, event):
    return LIFECYCLE.get((phase, event), (phase, 'refuse'))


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


def confirm(address, record, deadline, baseline=0):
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
        phase, effect = step(phase, state, status, turn - baseline, time.monotonic() >= deadline)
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


def clean_runtime_dirs(tree, error='dirty worktree'):
    """Refuse dirty trees; return only wholly untracked .pi directories for retirement."""
    runtimes = set()
    # Keep NUL-delimited paths literal, including carriage returns, for cleanup.
    status = subprocess.check_output(['git', '-C', tree, 'status', '--porcelain=v1', '-z',
                                      '-uall', '--ignore-submodules=none'])
    for item in os.fsdecode(status).split('\0'):
        if not item:
            continue
        if re.fullmatch(r'\?\? tickets/[^/]+\.md', item):
            raise ValueError(f'{error}: {item}. Possible stray copy: the ticket lives in '
                             'the main checkout; the coordinator may delete this copy only if the files match.')
        parents = Path(item[3:]).parts[:-1]
        if not item.startswith('?? ') or '.pi' not in parents:
            raise ValueError(f'{error}: {item}')
        relative = Path(*parents[:parents.index('.pi') + 1])
        runtime = tree / relative
        if runtime in runtimes:
            continue
        current = tree
        for part in relative.parts:
            current /= part
            if current.is_symlink() or not current.is_dir():
                raise ValueError(f'{error}: {item}')
        if git(tree, '--literal-pathspecs', 'ls-files', '-z', '--', relative):
            raise ValueError(f'{error}: {item}')
        runtimes.add(runtime)
    return runtimes


def round_tree(fields):
    tree = Path(fields['Worktree'])
    if not tree.is_dir() or tree.resolve() != tree:
        raise ValueError(f'inspect missing or invalid worktree: {tree}')
    head = check_tree(tree, fields['Branch'])
    # As in closeout, test sessions can leave runtime state in subfolders.
    clean_runtime_dirs(tree, f'dirty worktree: {tree}')
    return head


@contextmanager
def prepared(ticket, event):
    loop = document(ticket, 'loop')
    if not loop.exists():
        raise ValueError(f'no build prepared for {ticket}: run launch.py prepare first')
    with loop.open('r+') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if os.fstat(record.fileno()).st_nlink != 1:
            raise ValueError('loop must be a private file')
        text = record.read()
        fields = loop_record.read(ticket, text)
        if fields.get('Author') == 'coordinator':
            raise ValueError('coordinator change: no build brief')
        tickets = fields['Tickets'].split()
        if not tickets or tickets[0] != ticket:
            raise ValueError(f'ticket mismatch; inspect {loop}')
        phase, effect = lifecycle_step(fields['State'], event)
        if effect == 'check terminal':
            terminal = fields.get('Terminal', '').split()
            if not terminal or not re.fullmatch(r't[0-9a-z]+', terminal[0]):
                raise ValueError(f'no valid Terminal; inspect {loop}')
            if DESIGN_ROUND in fields['Design']:
                raise ValueError(f'design round; inspect {loop}')
            _, live = available(fields['Build name'], tickets, Path(fields['Worktree']), previous=terminal[0])
            if live:
                idle_turn(live)
            phase, effect = lifecycle_step(phase, 'live' if live else 'gone')
        if effect == 'refuse':
            reason = 'no launched terminal' if event == 'round' else 'already attempted'
            raise ValueError(f'{reason}; inspect {loop}')
        if effect != 'write round' and fields['Coordinator'] != os.environ['HC_TERMINAL_ID']:
            raise ValueError('ticket or coordinator mismatch')
        brief = Path(fields['Brief'])
        if brief.parent != loop.parent or brief.is_symlink():
            raise ValueError('unexpected brief path')
        yield record, fields, brief, text, effect


def prepare_round(ticket):
    with prepared(ticket, 'round') as (record, fields, _, text, _):
        head = round_tree(fields)
        brief = document(ticket, 'brief')
        report = document(ticket, 'report')
        if brief.exists() or report.exists():
            raise ValueError(f'inspect existing brief or report: {brief}, {report}')
        match = re.fullmatch(r'brief(-r(?:[2-9]|[1-9][0-9]+)\.md)', brief.name)
        if not match or report.name != 'report' + match[1]:
            raise ValueError(f'inspect mismatched round paths: {brief}, {report}')
        coordinator = os.environ['HC_TERMINAL_ID']
        if '\n' in coordinator or '\r' in coordinator:
            raise ValueError('invalid coordinator address')
        template = TEMPLATE.read_text().split('\n\n', 1)[1]
        template = template.replace('## Read first\n', '## This round\n<<FILL: This round>>\n\n'
                                    '## Read first\n- {previous_report}\n')
        body = template.format(ticket=ticket, tickets=', '.join(fields['Tickets'].split()),
                               coordinator=coordinator, worktree=fields['Worktree'], branch=fields['Branch'],
                               repo=Path.cwd(), report=report, previous_report=fields['Report'],
                               base=fields['Base SHA'], name=fields['Build name'])
        updates = {'Coordinator': coordinator, 'Brief': brief, 'Report': report,
                   'Fix rounds': int(fields['Fix rounds']) + 1, 'Round HEAD': head}
        kept = re.sub(r'^- (?:Coordinator|Brief|Report|Fix rounds|Round HEAD|Launch|Terminal): .*\n?',
                      '', text, flags=re.M)
        updates['Previous terminal'] = fields['Terminal'].split()[0]
        updated = kept.rstrip('\n') + '\n' + ''.join(f'- {key}: {value}\n' for key, value in updates.items())
        with brief.open('x') as file:
            file.write(body)
        rewrite(record, updated)
        print(brief)


def fill(ticket, source):
    with prepared(ticket, 'fill') as (_, _, brief, _, _):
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


def stopped_advice(ticket):
    lookup = f'hc ls --label ticket={ticket}'
    try:
        report = json.loads(output('docket', 'stalled', '--json', timeout=30))
        for row in report['tickets']:
            if row['id'] == ticket and row['accounted'].get('terminal'):
                return f"hc read {row['accounted']['terminal']}"
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        pass  # Try the live label just as when a review masks the terminal.
    try:
        rows = json.loads(output('hc', 'ls', '--label', f'ticket={ticket}', '--json'))['terminals']
        if len(rows) == 1 and rows[0]['address']:
            return f"hc read {rows[0]['address']}"
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        pass
    return f'find the build with {lookup}, then hc read <address>'


def check_round_pickup(ticket, ready, shown, stalled, live):
    if ready is None:
        raise ValueError(f"{ticket} absent from docket ready --go; docket show: {shown['status']}")
    pickup = ready['pickup']
    kind = stalled['accounted']['kind'] if stalled else None
    if ready.get('hold') is not None or kind == 'held':
        raise ValueError(f'{ticket} is held; review before running docket release {ticket}')
    # ready --go accounts for inherited Go and closed dependencies. Only hc can
    # confirm a stale claim has no writer, so start still checks every ticket.
    allowed = {'unclaimed': True, 'building': bool(live) or ready.get('stale_claim') is True,
               'turn_ended': bool(live)}
    if not allowed.get(pickup):
        raise ValueError(f'{ticket}: cannot resume pickup {pickup}; inspect docket ready --go')
    if live and stalled and stalled['accounted'].get('terminal') not in (None, live):
        raise ValueError(f'{ticket}: terminal mismatch; inspect docket stalled')
    if live and kind == 'turn_ended':
        return
    if kind in ('turn_ended', 'build_blocked', 'build_error', 'waiting_on_you', 'asked',
                'in_review', 'needs_design', 'waiting_for_slot'):
        raise ValueError(f'{ticket}: inspect docket stalled ({kind})')


def start(ticket):
    with prepared(ticket, 'start') as (record, fields, brief, loop_text, effect):
        resuming = effect == 'resume'
        name = fields['Build name']
        tickets = fields['Tickets'].split()
        text = brief.read_text()
        design = brief_design(text)
        if not text.strip() or '<<FILL:' in text:
            raise ValueError(f'fill all slots in {brief}')
        tree = Path(fields['Worktree'])
        check_branch(tree, fields['Branch'])
        head = round_tree(fields) if resuming else check_tree(tree, fields['Branch'])
        if head != fields.get('Round HEAD', fields['Base SHA']):
            raise ValueError('worktree HEAD changed since prepare')
        capacity = json.loads(output('docket', 'capacity', '--json'))
        if isinstance(capacity, dict) and capacity.get('status') == 'parked':
            raise ValueError(f'{ticket}: this project is parked; only the owner brings it back')
        if type(capacity['running']) is not int or capacity['running'] < 0:
            raise ValueError('Herdr unreadable; cannot check capacity')
        ready = json.loads(output('docket', 'ready', '--go', '--json'))
        rows = [row for row in ready if row['id'] == ticket]
        pickups = [row['pickup'] for row in rows]
        live = None
        if resuming:
            _, live = available(name, tickets, tree, previous=fields.get('Previous terminal'))
            _, effect = lifecycle_step('checking start', 'live' if live else 'gone')
        for pickup in pickups:
            if pickup == 'turn_ended' and live:
                continue
            if pickup in ('turn_ended', 'build_blocked', 'build_error'):
                raise ValueError(f'{ticket} {pickup}; {stopped_advice(ticket)} for the report, '
                                 'question or error; no second build launched')
        # Docket excludes needs_design from next even with free slots.
        proposal = pickups == ['needs_design'] and design == [DESIGN_ROUND]
        if proposal:
            why = next(row.get('why') for row in ready if row['id'] == ticket)
            if why not in ('missing', 'incomplete', 'not_approved'):
                raise ValueError(f'{ticket}: cannot launch a design round ({why})')
            remaining = capacity.get('remaining')
            if capacity.get('status') != 'available' or type(remaining) is not int or remaining <= 0:
                raise ValueError(f'{ticket}: no confirmed free slot for a design round')
        elif 'needs_design' in pickups:
            design_error(f'{ticket} needs design approval')
        if 'held' in pickups:
            raise ValueError(f'{ticket} is held; review before running docket release {ticket}')
        in_next = isinstance(capacity['next'], list) and ticket in capacity['next']
        if not live and not in_next and pickups in (['waiting_for_slot'], ['unclaimed']):
            if capacity.get('status') == 'global limit unset':
                raise ValueError(f'{ticket}: global limit unset; the owner must set the build limit')
            if capacity.get('status') == 'limit reached':
                raise ValueError(f'{ticket}: limit reached; wait for a running build to finish')
        if resuming:
            if len(rows) > 1:
                raise ValueError(f'{ticket}: ambiguous docket ready --go')
            shown = json.loads(output('docket', 'show', ticket, '--json')) if not rows else None
            stalled = json.loads(output('docket', 'stalled', '--json'))['tickets'] if rows else []
            accounted = next((row for row in stalled if row['id'] == ticket), None)
            check_round_pickup(ticket, rows[0] if rows else None, shown, accounted, live)
        elif not proposal and pickups != ['unclaimed']:
            raise ValueError(f'{ticket} not unclaimed in docket ready --go')
        if not resuming:
            available(name, tickets, tree)
        if not live and not proposal and not in_next:
            remaining = capacity.get('remaining')
            if not (resuming and capacity.get('status') == 'available' and type(remaining) is int and remaining > 0):
                raise ValueError(f'{ticket} not in docket capacity next')

        agent = ['pi', '--model', fields['Model']]
        if os.environ.get('COORDINATOR_HARNESS') == 'codex':
            # The report and ticket edits go to the main checkout, outside the worktree.
            agent = [Path(__file__).resolve().with_name('codex-docket'), '--model', fields['Model'],
                     '--add-dir', Path.cwd()]
        prompt = f'Read {brief} and do what it says.'
        command = ['hc', 'run', '--bg', '--outlive-parent', '--json', '--name', name,
                   '--cwd', tree, '--label', f'ticket={ticket}', '--label', f'herdr.space={name}',
                   '--', 'env', f'DEVSERVE_OWNER={name}', *agent, prompt]
        approved = check_approval(design, tickets, launching=not resuming, records=False)
        if resuming:
            old = fields['Design']
            none = ([NO_DESIGN], [NO_DESIGN.rstrip('.')])
            if not old and design in none:
                # Records from before launches wrote Design lines mean no design.
                for line in design:
                    note(record, 'Design', line)
            elif design != old:
                if not approved or old not in (*none, []):
                    design_error('round must match loop.md')
                replace_design(record, loop_text, old or ['no line recorded'], design)
        else:
            for line in design:
                note(record, 'Design', line)
        baseline = 0
        if effect == 'send':
            baseline = idle_turn(live)
            output('hc', 'send', live, prompt)
        # A refused send is retryable; even a failed run can leave a live terminal.
        note(record, 'Launch', 'attempted')
        deadline = time.monotonic() + 60
        try:
            address = live or json.loads(output(*command, timeout=60))['address']
            if not isinstance(address, str) or not address.strip():
                raise ValueError('missing hc run address')
            note(record, 'Terminal', address)
            print(address, flush=True)
            confirm(address, record, deadline, baseline)
            if live:
                return  # The first launch already held sibling tickets.
            for other in tickets[1:]:
                output('docket', 'hold', other, '--reason', f'Built in the same build as {ticket}',
                       '--waits-on', ticket)
                note(record, 'Held', other)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
            note(record, 'Check launch', exc)
            print(f'launch: {exc}; inspect {record.name}, do not relaunch', file=sys.stderr)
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
    prep.add_argument('--design', action='append', help=f'with --self: none, round or repeat {DESIGN_FORM}')
    fill_cmd = commands.add_parser('fill')
    fill_cmd.add_argument('--from', dest='source', required=True, type=Path)
    design_cmd = commands.add_parser('design', help='record an approved pick for a running build')
    design_cmd.add_argument('--design', action='append', required=True, help=f'repeat {DESIGN_FORM}')
    for command in (prep, fill_cmd, design_cmd, commands.add_parser('start'), commands.add_parser('round')):
        command.add_argument('ticket')
    args = parser.parse_args()
    if Path.cwd() != main_checkout(Path.cwd()):
        raise ValueError('run from the ticket repo main checkout')
    if not os.environ.get('HC_TERMINAL_ID'):
        raise ValueError('run from the coordinator terminal')
    if args.command == 'prepare':
        prepare(args)
    elif args.command == 'round':
        prepare_round(args.ticket)
    elif args.command == 'fill':
        fill(args.ticket, args.source)
    elif args.command == 'design':
        record_design(args.ticket, args.design)
    else:
        return start(args.ticket)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        print(f'launch: {exc}', file=sys.stderr)
        sys.exit(2)
