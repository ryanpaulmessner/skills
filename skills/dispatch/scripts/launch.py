#!/usr/bin/env python3
"""Prepare a docket build, then start it after the coordinator fills the brief."""

import argparse
from collections import namedtuple
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

# Isolated Python omits the script directory from the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ask
import branch_name
import loop_record
import instruct
import docket_query
import model_fallback
from github_origin import origin_repo


SYNC = runpy.run_path(str(Path(__file__).resolve().with_name('sync-main.py')))
TEMPLATE = Path(__file__).resolve().parents[1] / 'brief-template.md'
# A Codex coordinator cannot run the template's Claude Code default.
CODEX_DEFAULT = 'gpt-6.3-astra'


def output(*args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def terminal_labels(addr):
    labels = json.loads(output('hc', 'get', addr, '--json', timeout=10))['labels']
    if not isinstance(labels, dict):
        raise ValueError('invalid terminal labels')
    return labels


def initiative(addr, labels):
    if 'scope' not in labels:
        return None
    if not re.fullmatch(r'[A-Za-z0-9.-]+', labels['scope']):
        raise ValueError(f'invalid coordinator scope at {addr}')
    return labels['scope']


def coordinator_peers(address):
    """Unique live owners in this checkout, keyed by scope (None for repo)."""
    rows = json.loads(output('hc', 'ls', '--label', 'role=coordinator', '--json', timeout=10))['terminals']
    peers = {}
    for row in rows:
        addr = row['address']
        if (addr == address or '/' in addr or row['state'] != 'live'
                or Path(row['cwd']).resolve() != Path.cwd()):
            continue
        labels = terminal_labels(addr)
        if labels.get('role') != 'coordinator':
            continue
        peer = initiative(addr, labels)
        peers.setdefault(peer, []).append(addr)
    # A conflict falls back to the repo, just as in docket --scope repo.
    return {key: owners[0] for key, owners in peers.items() if len(owners) == 1}


def coordinator_scope():
    """Return the session initiative and unique peer owners in this checkout."""
    address = os.environ.get('HC_TERMINAL_ID')
    if not address:
        return None, set()
    labels = terminal_labels(address)
    own = initiative(address, labels) if labels.get('role') == 'coordinator' else None
    if own:
        return own, set()
    return None, set(coordinator_peers(address)) - {None}


def scope_flags(own, peers):
    return ['--scope', own or 'repo'] if own or peers else []


def owned_ids(own, peers, rows, ids):
    # Blocked siblings and instruction targets need not occur in ready or stalled.
    tickets = {row['id']: row for row in rows}
    owned = set()
    for key in ids:
        root = tickets[key]
        seen = set()
        while root['parent'] is not None:
            if root['id'] in seen:
                raise ValueError(f'parent cycle for {key}')
            seen.add(root['id'])
            root = tickets[root['parent']]
        epic = root['id'] if root['type'] == 'epic' else None
        if (epic == own if own else epic not in peers):
            owned.add(key)
    return owned


def check_scope(tickets):
    own, peers = coordinator_scope()
    if own or peers:
        rows = json.loads(output('docket', 'ls', '--json'))
        owned = owned_ids(own, peers, rows, tickets)
        for key in tickets:
            if key not in owned:
                raise ValueError(f'{key} outside coordinator scope {own or "repo"}')
    return own, scope_flags(own, peers)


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
        hint = ''
        if fields.get('Design') == [DESIGN_ROUND]:
            closeout = Path(__file__).resolve().with_name('closeout.py')
            hint = f'; retire the finished design round first: python3 {closeout} retire {ticket} --design-round'
        raise ValueError(f'inspect existing build: {loop}{hint}')
    return previous


def main_checkout(tree):
    first = git(tree, 'worktree', 'list', '--porcelain', '-z').split('\0', 1)[0]
    return Path(first.removeprefix('worktree ')).resolve(strict=True)


def check_branch(tree, branch, tickets=None):
    checkout = main_checkout(tree)
    names = SYNC['branches'](checkout)
    if names:
        default, work = names
        if branch in ('main', 'master', default):
            raise ValueError(f'default branch: {branch}')
        if branch == work:
            raise ValueError(f'work branch: {branch}')
        if tickets is not None and branch_name.needs_recognized_branch(checkout):
            branch_name.check_branch_name(branch, tickets)
        return SYNC['remote_tip'](work, checkout) if work != default else 'HEAD'
    default = subprocess.run(['git', '-C', tree, 'symbolic-ref', '-q', 'refs/remotes/origin/HEAD'],
                             capture_output=True, text=True, check=False)
    if default.returncode not in (0, 1):
        raise ValueError('cannot determine default branch')
    remote = default.stdout.strip().removeprefix('refs/remotes/origin/')
    if not remote and 'origin' in git(tree, 'remote').splitlines():
        url = git(tree, 'remote', 'get-url', 'origin')
        if 'github.com' in url:
            remote = output('gh', 'repo', 'view', origin_repo(tree), '--json', 'defaultBranchRef',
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


def ticket_terminals(ticket):
    # hc ls omits labels. Subtract chats without dropping a concurrent build.
    rows = json.loads(output('hc', 'ls', '--label', f'ticket={ticket}', '--json'))['terminals']
    if not isinstance(rows, list):
        raise ValueError(f'invalid terminal listing for {ticket}')
    if not rows:
        return []
    chats = json.loads(output('hc', 'ls', '--label', 'role=issue-chat', '--json'))['terminals']
    addresses = {row['address'] for row in chats}
    return [row for row in rows if row['address'] not in addresses]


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
    for ticket in tickets:
        rows = ticket_terminals(ticket)
        expected = [live] if live and ticket == tickets[0] else []
        if [row['address'] for row in rows] != expected:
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
SPECIFIED = 'Specified: the owner described the look'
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
    """Map visible tickets to owner quotes or checked picks (None for unread pick records)."""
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
    # Anonymous Specified and None lines bind by ticket order. Preserve legacy
    # builds with a single None or only the labelled tickets' named picks.
    per_ticket = SPECIFIED in lines
    none = (NO_DESIGN, NO_DESIGN.rstrip('.'))
    if per_ticket and len(lines) != len(tickets):
        raise ValueError('expected one Design line per ticket in ticket order')
    if not mockups and not (len(lines) == 1 and lines[0] in none):
        for index, line in enumerate(lines):
            if per_ticket and line in (SPECIFIED, *none):
                continue
            match = re.fullmatch(r'([\w.-]+) ([\w][\w.-]*) ([0-9a-f]{64}) (\S(?:.*\S)?)', line)
            if not match or match[1] in requests or match[1] not in tickets or len(line.splitlines()) != 1:
                design_error(f'expected "{NO_DESIGN}", "{SPECIFIED}" or {DESIGN_FORM}')
            if per_ticket and match[1] != tickets[index]:
                raise ValueError('expected Design lines in ticket order')
            requests[match[1]] = match.groups()[1:]
    approved = {}
    for index, ticket in enumerate(tickets):
        shown = read('show', ticket)
        labels = shown.get('labels')
        if not isinstance(labels, list) or not all(isinstance(label, str) for label in labels):
            design_error(f'unreadable labels for {ticket}')
        specified = shown.get('visual') == 'specified'
        if specified != (per_ticket and lines[index] == SPECIFIED) or (specified and 'design' in labels):
            raise ValueError(f'{ticket}: "{SPECIFIED}" requires a specified ticket without the design label')
        if specified:
            quote = shown.get('visual_quote')
            if not isinstance(quote, str) or not quote.strip():
                raise ValueError(f'{ticket}: missing visual_quote')
            approved[ticket] = quote
            continue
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
    lines = []
    for line in sections[0].strip().splitlines():
        # A retry may already have the generated quote. Always refresh it from docket.
        if lines and lines[-1] == SPECIFIED and line.startswith('> '):
            continue
        lines.append(line)
    return lines


def quoted_brief(text, tickets, design, approved):
    rendered = []
    for ticket, line in zip(tickets, design):
        rendered.append(line)
        if line == SPECIFIED:
            rendered.extend('> ' + part for part in approved[ticket].splitlines())
    return re.sub(r'^## Design\n.*?(?=^## |\Z)', lambda _: '## Design\n' + '\n'.join(rendered) + '\n\n',
                  text, flags=re.M | re.S)


def claude_model(model):
    """Return the Claude Code model named by a claude:<model> spec, else None."""
    harness, name = model_fallback.parse(model)
    if harness != 'claude':
        return None
    if codex():
        raise ValueError(f'{model} runs in Claude Code; unset COORDINATOR_HARNESS for this command')
    if not model_fallback.valid(model):
        raise ValueError(f'invalid Claude Code model: {model}')
    return name


def claude_config():
    base = os.environ.get('CLAUDE_CONFIG_DIR')
    return (Path(base) if base else Path.home()) / '.claude.json'


def trust_claude_worktree(tree):
    """Record Claude Code's folder trust for a build worktree dispatch created (the owner's choice), so the build
    does not stop on "Trust this folder?". Only this folder's key changes; a main checkout is refused."""
    tree = Path(tree).resolve()
    if tree == main_checkout(tree):
        raise ValueError(f'refusing to record Claude Code trust for a main checkout: {tree}')
    config = claude_config().resolve()  # Replace a linked file's target, not the link.
    try:
        data = json.loads(config.read_text()) if config.exists() else {}
    except (OSError, ValueError) as exc:
        raise ValueError(f'cannot read {config}: {exc}') from exc
    projects = data.setdefault('projects', {}) if isinstance(data, dict) else None
    if not isinstance(projects, dict) or not isinstance(projects.setdefault(str(tree), {}), dict):
        raise ValueError(f'unexpected shape in {config}; not recording trust')
    if projects[str(tree)].get('hasTrustDialogAccepted') is True:
        return
    projects[str(tree)]['hasTrustDialogAccepted'] = True
    with tempfile.NamedTemporaryFile('w', dir=config.parent, prefix='.claude.json.', delete=False) as staged:
        json.dump(data, staged, indent=2)
    if config.exists():
        os.chmod(staged.name, config.stat().st_mode & 0o777)
    os.replace(staged.name, config)


def claude_command(model, *args):
    # Auto mode (the owner's choice): Claude Code's classifier reviews each action, and the house hooks
    # in the user's settings still run. A blocked action stops the build like any other question.
    # The history is compacted at 150,000 tokens, so later steps re-read less (models.md, Context).
    return ['claude', '--model', model, '--permission-mode', 'auto', '--autocompact', '150000', *args]


def codex():
    return os.environ.get('COORDINATOR_HARNESS') == 'codex'


def check_pi_model(model):
    if claude_model(model) is not None:
        return
    if not re.fullmatch(r'[\w][\w.-]*/\S+', model):
        raise ValueError(f'Pi model must be provider/model, got {model!r}; pass --model provider/model or claude:model')


def check_provider(model):
    if claude_model(model) is not None:
        if not shutil.which('claude'):
            raise ValueError('claude is not on PATH; choose another model')
        return
    if codex():
        listing = json.loads(output('codex', 'debug', 'models', timeout=15))
        models = listing.get('models') if isinstance(listing, dict) else None
        if not isinstance(models, list) or not all(isinstance(row, dict) for row in models):
            raise ValueError('invalid response from codex debug models')
        if not model or not any(row.get('slug') == model for row in models):
            raise ValueError(f'codex lists no model named {model}')
        return
    check_pi_model(model)
    provider, _, _ = model.partition('/')
    try:
        listing = output('pi', '--list-models', provider, stderr=subprocess.PIPE, timeout=15)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f'launch: cannot run pi --list-models: {exc}; skipping provider check', file=sys.stderr)
        return
    # pi fuzzy-matches across columns and prints a message on an empty result.
    if not any(line.split()[:1] == [provider] for line in listing.splitlines()):
        raise ValueError(f'pi lists no models for {provider}; choose another model')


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
    own, _ = check_scope(tickets)
    if args.self:
        if not args.design:
            design_error(f'--self requires --design none, --design specified, --design round or --design "{DESIGN_FORM}"')
        design = [{'none': NO_DESIGN, 'specified': SPECIFIED, 'round': DESIGN_ROUND}.get(line, line) for line in args.design]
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
    model = args.model or (CODEX_DEFAULT if codex() else header.split(': ', 1)[1])
    if (not args.self and not args.model and model_fallback.parse(model)[0] == 'claude'
            and not shutil.which('claude')):
        raise ValueError(f'claude is not on PATH for the default {model}; name a model with --model')
    if codex():
        model = model.removeprefix('openai-codex/')
    coordinator = os.environ['HC_TERMINAL_ID']
    if any('\n' in str(v) or '\r' in str(v) for v in (tree, repo, model, coordinator, *tickets)):
        raise ValueError('multiline loop field')
    if not args.self:
        claude_model(model)  # Refuse a Claude Code model under a Codex coordinator.
    if not args.self and not codex():
        check_pi_model(model)
    if args.command == 'go' and not args.self:
        check_provider(model)
    if not args.worktree or not tree.exists():
        start_point = check_branch(repo, args.branch, tickets=tickets)
        if tree.exists() or tree.is_symlink():
            raise ValueError(f'worktree path in use: {tree}')
        git(repo, 'worktree', 'add', '--no-track', '-b', args.branch, tree, start_point)
    else:
        check_branch(tree, args.branch, tickets=tickets)
    base = check_tree(tree, args.branch)
    fields = {'Build name': args.name, 'Tickets': ' '.join(tickets), 'Worktree': tree,
              'Branch': args.branch, 'Base SHA': base, 'Coordinator': coordinator}
    if own:
        fields['Coordinator scope'] = own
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
    return model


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
        if SPECIFIED in old or SPECIFIED in lines:
            raise ValueError('a specified look requires a fresh build, not a replacement pick')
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
    ('launched', 'restart'): ('checking restart', 'check terminal'),
    ('round launched', 'restart'): ('checking restart', 'check terminal'),
    ('checking restart', 'gone'): ('launched', 'restart'),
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


PiStatus = namedtuple('PiStatus', ('provider', 'model', 'pin'))
TRUST_PROMPT = 'Trust project folder?'
TRUST_REFUSAL_KEYS = ('down', 'down', 'down', 'down', 'enter')
_PI_MODEL_LEVEL_RE = re.compile(r'\((?P<provider>[\w.-]+)\)\s+(?P<model>[^\s•]+)\s+•\s+\S+')
_PI_MODEL_PLAIN_RE = re.compile(r'\((?P<provider>[\w.-]+)\)\s+(?P<model>\S+)')
_BIFROST_RE = re.compile(r'Bifrost\s*·\s*(?P<pin>pinned|on|off)\b')


def parse_pi_status(screen):
    lines = [line.strip() for line in screen.splitlines() if line.strip()]
    pin = None
    bifrost_idx = None
    for idx in range(len(lines) - 1, -1, -1):
        match = _BIFROST_RE.search(lines[idx])
        if match:
            pin = match.group('pin')
            bifrost_idx = idx
            break
    if bifrost_idx is not None and bifrost_idx > 0:
        above = lines[bifrost_idx - 1]
        match = _PI_MODEL_LEVEL_RE.search(above) or _PI_MODEL_PLAIN_RE.search(above)
        if match:
            return PiStatus(match.group('provider'), match.group('model'), pin)
    for idx in range(len(lines) - 1, -1, -1):
        match = _PI_MODEL_LEVEL_RE.search(lines[idx])
        if match:
            matched_pin = pin if bifrost_idx is not None and idx < bifrost_idx else None
            return PiStatus(match.group('provider'), match.group('model'), matched_pin)
    return PiStatus(None, None, pin)


def status_matches(parsed, expected):
    if parsed.model is None or parsed.provider is None:
        return False
    provider, sep, model = expected.partition('/')
    if sep:
        return parsed.provider == provider and parsed.model == model
    return parsed.model == expected


def has_trust_prompt(screen):
    return TRUST_PROMPT in screen


def trust_prompt_command(address):
    return ['hc', 'keys', address, *TRUST_REFUSAL_KEYS]


def model_switch_commands(address, model):
    typed = ['space' if ch == ' ' else ch for ch in f'/model {model}']
    return [
        ['hc', 'keys', address, *typed],
        ['hc', 'keys', address, 'enter'],
        ['hc', 'keys', address, 'enter'],
    ]


def bifrost_pin_commands(address):
    # One enter: live Pi runs /bifrost pin on it. A second enter would hit an empty input.
    typed = ['space' if ch == ' ' else ch for ch in '/bifrost pin']
    return [
        ['hc', 'keys', address, *typed],
        ['hc', 'keys', address, 'enter'],
    ]


# Settled states (confirmed, unconfirmed) have no outgoing transitions:
# a failed check never sends a second run or a second prompt.
STARTUP = {
    ('booting', 'deadline'): ('unconfirmed', 'diagnose'),
    ('booting', 'not-live'): ('unconfirmed', 'diagnose'),
    ('booting', 'trust-prompt'): ('trust-answered', 'refuse-trust'),
    ('booting', 'pinned'): ('pending', 'send-prompt'),
    ('booting', 'needs-pin'): ('switching', 'switch-model'),
    ('booting', 'pin-current'): ('pinning', 'pin-command'),
    ('booting', 'waiting'): ('booting', 'wait'),

    ('trust-answered', 'deadline'): ('unconfirmed', 'diagnose'),
    ('trust-answered', 'not-live'): ('unconfirmed', 'diagnose'),
    ('trust-answered', 'trust-prompt'): ('trust-answered', 'wait'),
    ('trust-answered', 'pinned'): ('pending', 'send-prompt'),
    ('trust-answered', 'needs-pin'): ('switching', 'switch-model'),
    ('trust-answered', 'pin-current'): ('pinning', 'pin-command'),
    ('trust-answered', 'waiting'): ('trust-answered', 'wait'),

    ('switching', 'deadline'): ('unconfirmed', 'diagnose'),
    ('switching', 'not-live'): ('unconfirmed', 'diagnose'),
    ('switching', 'trust-prompt'): ('switching', 'wait'),
    ('switching', 'pinned'): ('pending', 'send-prompt'),
    ('switching', 'needs-pin'): ('switching', 'wait'),
    ('switching', 'pin-current'): ('pinning', 'pin-command'),
    ('switching', 'waiting'): ('switching', 'wait'),

    # Entered once per start; the typed pin command is never repeated.
    ('pinning', 'deadline'): ('unconfirmed', 'diagnose'),
    ('pinning', 'not-live'): ('unconfirmed', 'diagnose'),
    ('pinning', 'pinned'): ('pending', 'send-prompt'),
    ('pinning', 'pin-current'): ('pinning', 'wait'),
    ('pinning', 'needs-pin'): ('pinning', 'wait'),
    ('pinning', 'trust-prompt'): ('pinning', 'wait'),
    ('pinning', 'waiting'): ('pinning', 'wait'),

    ('pending', 'deadline'): ('unconfirmed', 'diagnose'),
    ('pending', 'not-live'): ('unconfirmed', 'diagnose'),
    ('pending', 'active'): ('confirmed', 'hold'),
    ('pending', 'idle'): ('pending', 'wait'),
}


def startup_step(phase, event):
    return STARTUP.get((phase, event), ('invalid', 'refuse'))


SCREEN_PHASES = frozenset({'booting', 'trust-answered', 'switching', 'pinning'})


def classify_startup(phase, state, status, turn, baseline, expired, screen=None, expected_model=None):
    base = f'state={state} status={status} turn={turn}'
    if expired:
        return 'deadline', base
    if state != 'live':
        return 'not-live', base
    if phase in SCREEN_PHASES:
        if has_trust_prompt(screen or ''):
            return 'trust-prompt', f'{base} trust-prompt'
        parsed = parse_pi_status(screen or '')
        if parsed.model is None:
            return 'waiting', f'{base} screen=no-status'
        pin = parsed.pin or 'none'
        info = f'{base} model={parsed.provider}/{parsed.model} pin={pin}'
        if status_matches(parsed, expected_model):
            if parsed.pin == 'pinned':
                return 'pinned', info
            if parsed.pin is None:
                # No Bifrost line: /bifrost may not exist, and typing it would send it as a prompt.
                return 'waiting', f'{info} screen=no-bifrost'
            return 'pin-current', info
        return 'needs-pin', info
    if status == 'working' or (turn - baseline) >= 1:
        return 'active', base
    return 'idle', base


def type_keys(address, commands, deadline):
    for idx, cmd in enumerate(commands):
        if idx:
            time.sleep(max(0, min(0.15, deadline - time.monotonic())))
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        output(*cmd, timeout=remaining)


def confirm(address, record, deadline, baseline=0, *, pi_model=None, prompt=None):
    phase = 'booting' if pi_model is not None else 'pending'
    last = None
    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            row = json.loads(output('hc', 'get', address, '--json', timeout=remaining))
        except subprocess.TimeoutExpired:
            break
        state, turn = row['state'], row.get('turn', 0)
        status = (row.get('status') or {}).get('state')
        screen = None
        if phase in SCREEN_PHASES and state == 'live':
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                screen = output('hc', 'read', '--lines', '0', address, timeout=remaining)
            except subprocess.TimeoutExpired:
                break
        expired = time.monotonic() >= deadline
        event, evidence = classify_startup(
            phase, state, status, turn, baseline, expired,
            screen=screen, expected_model=pi_model,
        )
        if (not expired or last is None) and evidence != last:
            note(record, 'Startup', evidence)
            last = evidence
        phase, effect = startup_step(phase, event)
        if effect == 'diagnose':
            break
        if effect == 'hold':
            return
        if effect == 'refuse-trust':
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            output(*trust_prompt_command(address), timeout=remaining)
            time.sleep(max(0, min(0.25, deadline - time.monotonic())))
            continue
        if effect == 'switch-model':
            type_keys(address, model_switch_commands(address, pi_model), deadline)
            time.sleep(max(0, min(0.25, deadline - time.monotonic())))
            continue
        if effect == 'pin-command':
            type_keys(address, bifrost_pin_commands(address), deadline)
            time.sleep(max(0, min(0.25, deadline - time.monotonic())))
            continue
        if effect == 'send-prompt':
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            baseline = turn
            output('hc', 'send', address, prompt, timeout=remaining)
            time.sleep(max(0, min(0.25, deadline - time.monotonic())))
            continue
        if effect != 'wait':
            raise ValueError(f'invalid startup transition for {address}: {phase}/{event}')
        # wait can return immediately for idle agents. Bound both wait and retry rate.
        then = time.monotonic()
        if then >= deadline:
            break
        try:
            output('hc', 'wait', address, '--timeout', '1', '--json', timeout=deadline - then)
        except subprocess.TimeoutExpired:
            break
        except subprocess.CalledProcessError as exc:
            if exc.returncode != 9:  # 9 = blocked (e.g. trust prompt or picker)
                raise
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
            if event == 'round' and DESIGN_ROUND in fields['Design']:
                raise ValueError(f'design round; inspect {loop}')
            _, live = available(fields['Build name'], tickets, Path(fields['Worktree']), previous=terminal[0])
            if live and event == 'restart':
                raise ValueError(f'recorded terminal {live} is still live')
            if live:
                idle_turn(live)
            phase, effect = lifecycle_step(phase, 'live' if live else 'gone')
        if effect == 'refuse':
            reason = 'no launched terminal' if event in ('round', 'restart') else 'already attempted'
            raise ValueError(f'{reason}; inspect {loop}')
        if effect != 'write round' and fields['Coordinator'] != os.environ['HC_TERMINAL_ID']:
            raise ValueError('ticket or coordinator mismatch')
        brief = Path(fields['Brief'])
        if brief.parent != loop.parent or brief.is_symlink():
            raise ValueError('unexpected brief path')
        yield record, fields, brief, text, effect


def prepare_round(ticket, source=None, model=None):
    with prepared(ticket, 'round') as (record, fields, previous, text, _):
        own, _ = check_scope(fields['Tickets'].split())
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
        checked_model = None
        if model is not None:
            if '\n' in model or '\r' in model:
                raise ValueError('multiline loop field')
            selected = model.removeprefix('openai-codex/') if codex() else model
            check_provider(selected)
            checked_model = selected
            harnesses = {model_fallback.parse(name)[0] for name in (selected, fields['Model'])}
            if selected != fields['Model'] and 'claude' in harnesses:
                # A live round reuses its terminal, which cannot change harness or take a new Claude Code model.
                _, live = available(fields['Build name'], fields['Tickets'].split(), Path(fields['Worktree']),
                                    previous=fields['Terminal'].split()[0])
                if live:
                    raise ValueError(f'{live} still runs {fields["Model"]}; stop that terminal before a round on {selected}')
        elif not codex():
            check_pi_model(fields['Model'])
        template = TEMPLATE.read_text().split('\n\n', 1)[1]
        template = template.replace('## Read first\n', '## This round\n<<FILL: This round>>\n\n'
                                    '## Read first\n- {previous_report}\n')
        body = template.format(ticket=ticket, tickets=', '.join(fields['Tickets'].split()),
                               coordinator=coordinator, worktree=fields['Worktree'], branch=fields['Branch'],
                               repo=Path.cwd(), report=report, previous_report=fields['Report'],
                               base=fields['Base SHA'], name=fields['Build name'])
        if source:
            body = render(body, source, previous)
        updates = {'Coordinator': coordinator, 'Brief': brief, 'Report': report,
                   'Fix rounds': int(fields['Fix rounds']) + 1, 'Round HEAD': head}
        if own:
            updates['Coordinator scope'] = own
        strip_keys = 'Coordinator|Coordinator scope|Brief|Report|Fix rounds|Round HEAD|Launch|Terminal|Previous terminal'
        if checked_model is not None:
            strip_keys += '|Model'
            updates['Model'] = checked_model
            updates['Round model'] = checked_model
        kept = re.sub(rf'^- (?:{strip_keys}): .*\n?', '', text, flags=re.M)
        updates['Previous terminal'] = fields['Terminal'].split()[0]
        updated = kept.rstrip('\n') + '\n' + ''.join(f'- {key}: {value}\n' for key, value in updates.items())
        with brief.open('x') as file:
            file.write(body)
        rewrite(record, updated)
        print(brief)
        return checked_model


MARKER = re.compile(r'^<<FILL: (.+?)>>(\r?\n|\Z)', re.MULTILINE)
HEADING = re.compile(r'^## ([^\r\n]+)\r?\n?', re.MULTILINE)


def render(text, source, previous=None):
    parts = HEADING.split(source.read_bytes().decode())
    sections = {}
    errors = []
    if parts[0].strip():
        errors.append('expected ## <blank name> before text')
    for name, body in zip(parts[1::2], parts[2::2]):
        if name in sections:
            errors.append(f'duplicate: {name}')
        sections[name] = body

    if previous:
        if not sections.get('This round', '').strip():
            raise ValueError('expected ## This round with findings')
        old = HEADING.split(previous.read_bytes().decode())
        carried = dict(zip(old[1::2], old[2::2]))
        # Carry whole rendered sections: Skills and Browser checks already include
        # template instructions. Keep fresh standing rules and report addresses.
        parts = HEADING.split(text)
        for i in range(1, len(parts), 2):
            heading, body = parts[i:i+2]
            marker = MARKER.search(body)
            if marker and marker[1] not in sections and heading in carried:
                sections[marker[1]] = carried[heading]
                parts[i+1] = marker[0]
            parts[i] = f'## {heading}\n'
        text = ''.join(parts)

    blanks = {match[1] for match in MARKER.finditer(text)}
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

    return MARKER.sub(substitute, text)


def fill(ticket, source):
    with prepared(ticket, 'fill') as (_, _, brief, _, _):
        if not re.fullmatch(r'brief(?:-r[0-9]+)?\.md', brief.name):
            raise ValueError('unexpected brief path')
        text = brief.read_bytes().decode()
        if not MARKER.search(text):
            raise ValueError(f'no blanks in {brief}')
        filled = render(text, source)
        replace_brief(brief, filled)
        print(f'filled {brief}')


def replace_brief(brief, text):
    with tempfile.TemporaryDirectory(dir=brief.parent) as temp:
        replacement = Path(temp) / brief.name
        replacement.write_text(text)
        replacement.chmod(brief.stat().st_mode & 0o777)
        replacement.replace(brief)


def stopped_advice(ticket, flags):
    lookup = f'hc ls --label ticket={ticket}'
    try:
        report = json.loads(output('docket', 'stalled', *flags, '--json', timeout=30))
        for row in report['tickets']:
            if row['id'] == ticket and row['accounted'].get('terminal'):
                return f"hc read {row['accounted']['terminal']}"
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        pass  # Try the live label just as when a review masks the terminal.
    try:
        rows = ticket_terminals(ticket)
        if len(rows) == 1 and rows[0]['address']:
            return f"hc read {rows[0]['address']}"
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        pass
    return f'find the build with {lookup}, then hc read <address>'


def slots_supported():
    """docket-nwi.13 adds `docket slot`. Before it, slot calls are skipped and jobs run as before."""
    try:
        return subprocess.run(['docket', 'slot', '--help'], capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def slot_ask(ticket, kind):
    """Ask docket for a slot for a finishing job. Returns only on a grant; nothing may be sent before this."""
    if not slots_supported():
        return
    capacity = json.loads(output('docket', 'capacity', '--json'))
    granted = capacity.get('granted') if isinstance(capacity, dict) else None
    if any(isinstance(row, dict) and row.get('ticket') == ticket for row in granted or []):
        return  # A rerun after the grant: a ticket has one job at a time, and its grant is already held.
    result = subprocess.run(['docket', 'slot', 'ask', ticket, kind, '--json'],
                            capture_output=True, text=True, timeout=60)
    if result.returncode == 2:
        raise ValueError(f'{ticket}: docket refused the {kind} slot ask: {result.stderr.strip() or result.stdout.strip()}')
    if result.returncode:
        raise ValueError(f'docket slot ask {ticket} {kind} exited {result.returncode}: {result.stderr.strip()}')
    reply = json.loads(result.stdout)
    state = reply.get('state') if isinstance(reply, dict) else None
    if state == 'granted':
        return
    if state == 'waiting':
        raise ValueError(f'{ticket}: waiting for a slot; nothing sent; rerun on the grant')
    raise ValueError(f'{ticket}: {kind} slot ask returned {state}; nothing sent')


def grant_jobs(design, *, resuming, restart, rounds):
    """Finishing jobs whose grant admits this start outside capacity next; the first is the one to ask for."""
    if DESIGN_ROUND in design:
        return ()
    # One `round` delivers a fix, a resume or a step-up, so the loop cannot tell them apart.
    if resuming or (restart and rounds):
        return ('fix_round', 'resume', 'step_up')
    picked = any(line not in (NO_DESIGN, NO_DESIGN.rstrip('.'), SPECIFIED) for line in design)
    jobs = ('after_pick',) if picked else ()  # check_approval verifies the pick before anything is sent.
    return (*jobs, 'resume', 'step_up') if restart else jobs


def require_grant(capacity, ticket, jobs, *, command='start', now=None):
    """Refuse unless capacity grants this ticket one unexpired slot for one of jobs."""
    if not jobs:
        raise ValueError(f'{ticket}: an after_pick grant starts only a real build with an approved pick '
                         'under ## Design')
    again = (f'run docket slot ask {ticket} {jobs[0]}, wait for the Slot granted notice, '
             f'then launch.py {command} {ticket}')
    grants = capacity.get('granted', [])
    if not isinstance(grants, list) or not all(isinstance(row, dict) for row in grants):
        raise ValueError(f'{ticket}: unreadable docket grants; {again}')
    rows = [row for row in grants if row.get('ticket') == ticket]
    if not rows:
        raise ValueError(f'{ticket} not in docket capacity next and has no slot grant; {again}')
    if len(rows) > 1:
        raise ValueError(f'{ticket}: more than one docket grant; {again}')
    try:
        job = rows[0]['job']
        expires = model_fallback.timestamp(rows[0]['expires'])
    except (KeyError, ValueError) as exc:
        raise ValueError(f'{ticket}: unreadable docket grant; {again}') from exc
    if job not in jobs:
        raise ValueError(f'{ticket}: slot granted for {job}, not {" or ".join(jobs)}; {again}')
    if expires <= (now or datetime.now(timezone.utc)):
        raise ValueError(f'{ticket}: slot grant for {job} lapsed; {again}')


def check_round_pickup(ticket, ready, shown, stalled, live, in_next, *, admitted=False, grant_error=None):
    if ready is None:
        raise ValueError(f"{ticket} absent from docket ready --go; docket show: {shown['status']}")
    pickup = ready['pickup']
    kind = stalled['accounted']['kind'] if stalled else None
    if kind == 'waiting_for_undo':
        raise ValueError(f'{ticket}: wait for the undo window to end')
    if ready.get('hold') is not None or kind == 'held':
        raise ValueError(f'{ticket} is held; review before running docket release {ticket}')
    # ready --go accounts for inherited Go and closed dependencies. Only hc can
    # confirm a stale claim has no writer, so start still checks every ticket.
    allowed = {'unclaimed': True, 'building': bool(live) or ready.get('stale_claim') is True,
               'turn_ended': bool(live), 'granted': bool(live) or in_next or admitted,
               'waiting_for_slot': admitted or (bool(live) and in_next)}
    if not allowed.get(pickup):
        if grant_error and pickup in ('granted', 'waiting_for_slot'):
            raise grant_error
        if pickup == 'map':
            raise ValueError(f'{ticket} is a map (owner planning session); never launches a build')
        raise ValueError(f'{ticket}: cannot resume pickup {pickup}; inspect docket ready --go')
    if live and stalled and stalled['accounted'].get('terminal') not in (None, live):
        raise ValueError(f'{ticket}: terminal mismatch; inspect docket stalled')
    if live and kind == 'turn_ended':
        return
    if pickup in ('granted', 'waiting_for_slot') and kind in (None, 'waiting_for_slot'):
        return  # docket granted it, or it is next with a live build; allowed above
    if kind in ('turn_ended', 'build_blocked', 'build_error', 'waiting_on_you', 'asked',
                'in_review', 'needs_design', 'waiting_for_slot'):
        raise ValueError(f'{ticket}: inspect docket stalled ({kind})')


def start(ticket, *, restart=False, model=None, checked_model=None):
    event = 'restart' if restart else 'start'
    with ExitStack() as build, ExitStack() as registration:
        registration.enter_context(ask.git_lock())
        # Restart checks the previous terminal inside prepared(). Keep that check
        # under the registration lock, but only hold the loop during confirmation.
        if restart:
            registration.enter_context(instruct.checkout_lock())
        record, fields, brief, loop_text, effect = build.enter_context(prepared(ticket, event))
        resuming = effect == 'resume'
        name = fields['Build name']
        tickets = fields['Tickets'].split()
        text = brief.read_text()
        design = brief_design(text)
        if not text.strip() or '<<FILL:' in text:
            raise ValueError(f'fill all slots in {brief}')
        tree = Path(fields['Worktree'])
        check_branch(tree, fields['Branch'])
        head = round_tree(fields) if resuming or restart else check_tree(tree, fields['Branch'])
        if restart:
            expected_head = fields.get('Round HEAD', fields['Base SHA'])
            if head != expected_head:
                raise ValueError('worktree HEAD differs from recorded round head'
                                 if 'Round HEAD' in fields else 'worktree HEAD differs from recorded base')
            report = Path(fields['Report'])
            if os.path.lexists(report):
                raise ValueError(f'existing report: {report}')
            if report != document(ticket, 'report'):
                raise ValueError(f'unexpected report path: {report}')
            if model is not None and ('\n' in model or '\r' in model):
                raise ValueError('multiline loop field')
        else:
            registration.enter_context(instruct.checkout_lock())
        if head != fields.get('Round HEAD', fields['Base SHA']):
            raise ValueError('worktree HEAD changed since prepare')
        own, flags = check_scope(tickets)
        # This dispatch-only field is not part of docket doc show's projection.
        if loop_record.fields(loop_text).get('Coordinator scope') != own:
            raise ValueError(f'{ticket}: coordinator scope changed since prepare')
        selected = fields['Model'] if model is None else model
        if codex():
            selected = selected.removeprefix('openai-codex/')
        else:
            check_pi_model(selected)
        if selected != checked_model:
            check_provider(selected)
        capacity = json.loads(output('docket', 'capacity', '--json'))
        if isinstance(capacity, dict) and capacity.get('status') == 'parked':
            raise ValueError(f'{ticket}: this project is parked; only the owner brings it back')
        if type(capacity['running']) is not int or capacity['running'] < 0:
            raise ValueError('Herdr unreadable; cannot check capacity')
        ready = json.loads(output('docket', 'ready', '--go', *flags, '--json'))
        rows = [row for row in ready if row['id'] == ticket]
        pickups = [row['pickup'] for row in rows]
        if 'waiting_for_undo' in pickups:
            raise ValueError(f'{ticket}: wait for the undo window to end')
        live = None
        if resuming:
            _, live = available(name, tickets, tree, previous=fields.get('Previous terminal'))
            _, effect = lifecycle_step('checking start', 'live' if live else 'gone')
        for pickup in pickups:
            if pickup == 'turn_ended' and live:
                continue
            if pickup in ('turn_ended', 'build_blocked', 'build_error'):
                raise ValueError(f'{ticket} {pickup}; {stopped_advice(ticket, flags)} for the report, '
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
        # Docket lists finishing jobs only in granted, never in next.
        admitted, grant_error = False, None
        if not live and not in_next:
            jobs = grant_jobs(design, resuming=resuming, restart=restart, rounds=fields.get('Fix rounds', '0') != '0')
            grants = capacity.get('granted')
            stray = isinstance(grants, list) and any(isinstance(row, dict) and row.get('ticket') == ticket
                                                     and row.get('job') == 'after_pick' for row in grants)
            if jobs or stray:
                try:
                    require_grant(capacity, ticket, jobs, command=event)
                    admitted = True
                except ValueError as exc:
                    grant_error = exc
        granted = in_next and any(isinstance(row, dict) and row.get('ticket') == ticket
                                  for row in capacity.get('granted') or [])
        # A granted slot is held for this ticket, so a full limit does not contradict it.
        granted = granted or (in_next and pickups in (['granted'], ['waiting_for_slot']))
        if not live and in_next and not granted:
            # Do not trust a contradictory capacity snapshot, even with a queued ID.
            remaining = capacity.get('remaining', 1)  # older snapshots omit this field
            if (capacity.get('status', 'available') != 'available'
                    or type(remaining) is not int or remaining <= 0):
                raise ValueError(f'{ticket}: inconsistent docket capacity, no confirmed free slot')
        if not live and not in_next and not admitted and pickups in (['waiting_for_slot'], ['unclaimed']):
            if capacity.get('status') == 'global limit unset':
                raise ValueError(f'{ticket}: global limit unset; the owner must set the build limit')
            if capacity.get('status') == 'limit reached' and not grant_error:
                raise ValueError(f'{ticket}: limit reached; wait for a running build to finish')
        if resuming or (restart and not proposal):
            if len(rows) > 1:
                raise ValueError(f'{ticket}: ambiguous docket ready --go')
            shown = json.loads(output('docket', 'show', ticket, '--json')) if not rows else None
            stalled = json.loads(output('docket', 'stalled', *flags, '--json'))['tickets'] if rows else []
            accounted = next((row for row in stalled if row['id'] == ticket), None)
            check_round_pickup(ticket, rows[0] if rows else None, shown, accounted, live, in_next,
                               admitted=admitted, grant_error=grant_error)
        # Docket capacity grants slots on read (docket-nwi.11) while ready --go may still say
        # waiting_for_slot, so a granted ticket in capacity next starts either way.
        elif (not proposal and pickups != ['unclaimed']
              and not ((in_next or admitted) and pickups in (['waiting_for_slot'], ['granted']))):
            if 'map' in pickups:
                raise ValueError(f'{ticket} is a map (owner planning session); never launches a build')
            if grant_error and pickups in (['waiting_for_slot'], ['granted']):
                raise grant_error
            raise ValueError(f'{ticket} not unclaimed in docket ready --go')
        if not resuming and not restart:
            available(name, tickets, tree)
        if not live and not proposal and not in_next and not admitted:
            remaining = capacity.get('remaining')
            if not ((resuming or restart) and capacity.get('status') == 'available' and type(remaining) is int and remaining > 0):
                raise grant_error or ValueError(f'{ticket} not in docket capacity next')

        agent = ['pi', '--model', selected]
        if codex():
            # The report and ticket edits go to the main checkout, outside the worktree.
            agent = [Path(__file__).resolve().with_name('codex-docket'), '--model', selected,
                     '--add-dir', Path.cwd()]
        prompt = f'Read {brief} and do what it says.'
        in_claude = claude_model(selected)
        if in_claude is not None:
            agent = claude_command(in_claude, '--session-id', str(uuid.uuid4()))
        prompt_in_argv = codex() or in_claude is not None
        command = ['hc', 'run', '--bg', '--outlive-parent', '--json', '--name', name,
                   '--cwd', tree, '--label', f'ticket={ticket}', '--label', f'herdr.space={name}',
                   *(['--label', f'scope={own}'] if own else []),
                   '--', 'env', f'DEVSERVE_OWNER={name}', *agent,
                   *([prompt] if prompt_in_argv else [])]
        approved = check_approval(design, tickets, launching=not resuming, records=False)
        instruct.check_stops(tickets)  # Do not change Design on a refused start.
        if restart:
            if design != fields['Design']:
                design_error('restart must match loop.md')
        elif resuming:
            old = fields['Design']
            none = ([NO_DESIGN], [NO_DESIGN.rstrip('.')])
            if not old and design in none:
                # Records from before launches wrote Design lines mean no design.
                for line in design:
                    note(record, 'Design', line)
            elif design != old:
                if SPECIFIED in design or not approved or old not in (*none, []):
                    design_error('round must match loop.md')
                replace_design(record, loop_text, old or ['no line recorded'], design)
        else:
            for line in design:
                note(record, 'Design', line)
        if SPECIFIED in design:
            replace_brief(brief, quoted_brief(text, tickets, design, approved))
        baseline = idle_turn(live) if effect == 'send' else 0
        instruct.check_stops(tickets)
        if effect == 'send':
            output('hc', 'send', live, prompt)
        if in_claude is not None and not live:
            trust_claude_worktree(tree)
        # A refused send is retryable; even a failed run can leave a live terminal.
        if restart:
            stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            previous = fields['Terminal'].split()[0]
            if not loop_text.endswith('\n'):
                record.write('\n')
            note(record, 'Restart', f'{stamp} previous terminal {previous}, reason startup failed')
            if model is not None:
                note(record, 'Restart model', selected)
        else:
            note(record, 'Launch', 'attempted')
        deadline = time.monotonic() + 60
        try:
            address = live or json.loads(output(*command, timeout=60))['address']
            if not isinstance(address, str) or not address.strip():
                raise ValueError('missing hc run address')
            note(record, 'Restart terminal' if restart else 'Terminal', address)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
            return launch_error(record, exc)
        registration.close()
        try:
            print(address, flush=True)
            if not live and not prompt_in_argv:
                confirm(address, record, deadline, baseline, pi_model=selected, prompt=prompt)
            else:
                confirm(address, record, deadline, baseline)
            if live:
                return  # The first launch already held sibling tickets.
            claim_failed = False
            if not resuming:
                # The new terminal changes pickup to building. Use the pre-launch snapshot.
                claimable = {row['id'] for row in ready
                             if row.get('pickup') in ('unclaimed', 'granted', 'waiting_for_slot')
                             and row.get('status') != 'in_progress'}
                for target in tickets:
                    if target not in claimable:
                        continue
                    try:
                        output('docket', 'update', target, '--status', 'in_progress')
                    except (OSError, subprocess.SubprocessError) as exc:
                        claim_failed = True
                        message = f'claim {target} by hand: {exc}'
                        note(record, 'Check launch', message)
                        print(f'launch: {message}; do not relaunch', file=sys.stderr)
            for other in tickets[1:]:
                output('docket', 'hold', other, '--reason', f'Built in the same build as {ticket}',
                       '--waits-on', ticket)
                note(record, 'Held', other)
            if claim_failed:
                return 1
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
            return launch_error(record, exc)


def launch_error(record, exc):
    note(record, 'Check launch', exc)
    print(f'launch: {exc}; inspect {record.name}, do not relaunch', file=sys.stderr)
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    prep = argparse.ArgumentParser(add_help=False)
    prep.add_argument('ticket')
    prep.add_argument('--name', required=True)
    prep.add_argument('--branch', required=True)
    prep.add_argument('--also', nargs='+', action='extend', default=[])
    prep.add_argument('--worktree', type=Path)
    prep.add_argument('--model')
    prep.add_argument('--self', action='store_true')
    prep.add_argument('--design', action='append', help=f'with --self: none, specified, round or repeat {DESIGN_FORM}')
    go = commands.add_parser('go', parents=[prep], help='prepare, fill and start (prepare only for --self)')
    go.add_argument('--from', dest='source', type=Path, help='fills file, required unless --self')
    commands.add_parser('prepare', parents=[prep], help='prepare a worktree without starting')
    fill_cmd = commands.add_parser('fill', help='fill or retry a prepared brief')
    fill_cmd.add_argument('--from', dest='source', required=True, type=Path)
    design_cmd = commands.add_parser('design', help='record an approved pick for a running build')
    design_cmd.add_argument('--design', action='append', required=True, help=f'repeat {DESIGN_FORM}')
    start_cmd = commands.add_parser('start', help='start or retry a filled brief after a refused start')
    restart_cmd = commands.add_parser('restart', help='retry an untouched build after startup failed')
    restart_cmd.add_argument('--model')
    round_cmd = commands.add_parser('round', help='prepare a fix round, or fill and start it with --from')
    round_cmd.add_argument('--from', dest='source', type=Path, help='findings under ## This round; other fills optional')
    round_cmd.add_argument('--model')
    for command in (fill_cmd, design_cmd, start_cmd, restart_cmd, round_cmd):
        command.add_argument('ticket')
    args = parser.parse_args()
    if Path.cwd() != main_checkout(Path.cwd()):
        raise ValueError('run from the ticket repo main checkout')
    if not os.environ.get('HC_TERMINAL_ID'):
        raise ValueError('run from the coordinator terminal')
    if args.command in ('prepare', 'go'):
        if args.command == 'go' and not args.self and not args.source:
            go.error('--from is required for a build')
        with ask.git_lock():
            checked_model = prepare(args)
        if args.command == 'go' and not args.self:
            try:
                fill(args.ticket, args.source)
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
                raise ValueError(f'{exc}; retry launch.py fill {args.ticket} --from <file> '
                                 f'then launch.py start {args.ticket}') from exc
            return start(args.ticket, checked_model=checked_model)
    elif args.command == 'restart':
        return start(args.ticket, restart=True, model=args.model)
    elif args.command == 'round':
        if args.source:
            slot_ask(args.ticket, 'fix_round')  # Before any round writes: a waiting ask changes nothing.
        with ask.git_lock():
            checked_model = prepare_round(args.ticket, args.source, model=args.model)
        if args.source:
            return start(args.ticket, checked_model=checked_model)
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
