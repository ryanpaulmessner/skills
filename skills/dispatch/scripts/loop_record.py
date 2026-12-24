#!/usr/bin/env python3
"""Read and append validated updates to a dispatch loop.md record: model and terminal
changes, the append-only stage and runner logs, and tally."""
import argparse
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from typing import NamedTuple

_SCRIPTS = str(Path(__file__).resolve().parent)
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)
from docket_query import query
import model_fallback as fallback

REPO = Path(__file__).resolve().parents[3]
FACTORY_DIR = REPO / 'factory'


LABELS = ('Build name', 'Worktree', 'Branch', 'Base SHA', 'Coordinator', 'Author', 'Model',
          'Brief', 'Report', 'Round HEAD', 'Previous terminal', 'Terminal', 'Retiring design tip')


PATH_FIELDS = ('Worktree', 'Report', 'Brief')
PATH_LINE = re.compile(r'^(- (?:' + '|'.join(PATH_FIELDS) + r'): )(.+)$', re.M)
REVIEW_LINE = re.compile(r'^(- Reviewed: )(.+)( at \S+)$', re.M)


def home_relative(path):
    """Render a path under HOME for a record without touching other paths."""
    path = str(path)
    home = str(Path.home())
    if home != '/':
        if path == home:
            return '~'
        if path.startswith(home + '/'):
            return '~' + path[len(home):]
    return path


def format_fields(fields):
    return ''.join(f'- {key}: {home_relative(value) if key in PATH_FIELDS else value}\n'
                   for key, value in fields.items())


def shorten_path_lines(text):
    text = PATH_LINE.sub(lambda m: m[1] + home_relative(m[2]), text)
    return REVIEW_LINE.sub(lambda m: m[1] + home_relative(m[2]) + m[3], text)


def read(ticket, text):
    result = read_record(ticket, text)
    for key in PATH_FIELDS:
        if key in result:
            result[key] = os.path.expanduser(result[key])
    return result


def read_record(ticket, text):
    try:
        data = query('doc', 'show', 'loop', ticket)
    except ValueError as error:
        # docket appends Usage:/Try: to every exit-2 failure, including loop.md parse errors.
        lines = [line for line in str(error).splitlines() if not line.startswith(('Usage:', 'Try:'))]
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


def worktree_path(value):
    path = Path(value.strip()).expanduser()
    return path.resolve() if path.is_absolute() else None


def pi_session_dir(tree):
    root = Path(os.environ.get('PI_CODING_AGENT_SESSION_DIR')
                or Path(os.environ.get('PI_CODING_AGENT_DIR') or Path.home() / '.pi' / 'agent') / 'sessions')
    key = str(tree.resolve()).lstrip('/').translate(str.maketrans('/\\:', '---'))
    return root.resolve() / f'--{key}--'


def moved_from(text):
    return tuple(re.findall(r'^- Moved from: (/.+)$', text, re.M))


def terminal_cwd(row, tree, previous_paths=()):
    cwd = row.get('cwd')
    return (isinstance(cwd, str) and Path(cwd).is_absolute()
            and (Path(cwd).resolve() == tree
                 or (row.get('state') == 'finished' and cwd in previous_paths)))


def worktree_rewrite(text, old, new):
    if '\n' in str(new) or '\r' in str(new):
        raise ValueError(f'worktree path cannot be written to a loop record: {new!r}')
    lines = list(re.finditer(r'^- Worktree: ([^\r\n]+)(\r?\n|$)', text, re.M))
    if len(lines) != 1 or worktree_path(lines[0][1]) != old:
        raise ValueError('expected exactly one matching Worktree field')
    line = lines[0]
    newline = line[2] or '\n'
    return text[:line.start()] + f'- Worktree: {new}{newline}- Moved from: {old}{newline}' + text[line.end():]


@contextmanager
def lock_worktree_record(loop):
    # Same inode lock as launch and stage writes. Replacing the file would detach that lock.
    if loop.resolve() != loop or not loop.is_file():
        raise ValueError(f'unsafe loop record: {loop}')
    with loop.open('r+', encoding='utf-8', newline='') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        stat = os.fstat(record.fileno())
        if stat.st_nlink != 1 or not os.path.samestat(stat, loop.lstat()):
            raise ValueError(f'unsafe loop record: {loop}')
        yield record


def current_report(text):
    return os.path.expanduser(fields(text).get('Report', ''))


def reviewed(text, report):
    # Docket keeps repeated Reviewed lines in unknown, including earlier rounds.
    return any(os.path.expanduser(match[2]) == os.path.expanduser(report)
               for match in REVIEW_LINE.finditer(text))


def apply_restarts(result, text):
    # Docket rejects duplicate Model, Launch, Terminal and Coordinator fields.
    # Model, harness and coordinator switches carry into later rounds; only the
    # active attempt owns a terminal.
    harness = re.search(r'^- Harness: (.+)$', text, re.M)
    if harness:
        result['Harness'] = harness[1]
    harnesses = re.findall(r'^- (?:Restart|Fallback|Switch) harness: (.+)$', text, re.M)
    if harnesses:
        result['Harness'] = harnesses[-1]
    models = re.findall(r'^- (?:Restart|Round|Fallback|Switch) model: (.+)$', text, re.M)
    if models:
        result['Model'] = models[-1]
    coordinators = re.findall(r'^- Switch coordinator: (.+)$', text, re.M)
    if coordinators:
        result['Coordinator'] = coordinators[-1]
    current = text.rpartition('\n- Round HEAD: ')[2]
    _, restart, attempt = current.rpartition('\n- Restart: ')
    if restart:
        terminal = re.search(r'^- Terminal: (.+)$', attempt, re.M)
        if terminal:
            result['Terminal'] = terminal[1]
        else:
            result.pop('Terminal', None)  # hc run may fail before returning an address
            terminal = re.search(r'^- Restart terminal: (.+)$', attempt, re.M)
            if terminal:
                result['Terminal'] = terminal[1]
    return result


def output(*args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def main_checkout(tree):
    common = Path(output('git', '-C', str(tree), 'rev-parse', '--path-format=absolute', '--git-common-dir'))
    return common.parent


def check_model(model):
    harness, name = fallback.parse(model)
    if not fallback.valid(model):
        raise ValueError('expected --model provider/model, agy:model, claude:model or codex:model')
    if harness == 'claude':
        if not shutil.which('claude'):
            raise ValueError(f'cannot verify model {model}: claude is not on PATH')
        return harness, name
    if harness == 'codex':
        if not shutil.which('codex'):
            raise ValueError(f'cannot verify model {model}: codex is not on PATH')
        try:
            listed = fallback.codex_models()
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            raise ValueError(f'cannot verify model {model}: codex debug models failed: {exc}') from exc
        if name not in listed:
            raise ValueError(f'codex lists no model {name}; choose another model')
        return harness, name
    if harness == 'agy':
        try:
            listed = fallback.agy_models()
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError(f'cannot verify model {model} with agy models: {exc}') from exc
        if name not in listed:
            raise ValueError(f'agy models does not list {name}')
        return harness, name
    provider, _, model_id = name.partition('/')
    if (provider, model_id) == ('provider', 'model'):
        raise ValueError('pi --list-models does not list provider/model')
    try:
        listing = output('pi', '--list-models', provider, stderr=subprocess.PIPE, timeout=15)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f'cannot verify model {model} with pi --list-models: {exc}') from exc
    if not any(line.split()[:2] == [provider, model_id] for line in listing.splitlines()):
        raise ValueError(f'pi --list-models does not list {name}')
    return harness, name


def check_coordinator(address):
    if not re.fullmatch(r'[A-Za-z0-9][\w./:-]*', address):
        raise ValueError('expected a live hc address for --coordinator')
    try:
        info = json.loads(output('hc', 'get', address, '--json', stderr=subprocess.PIPE, timeout=10))
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ValueError(f'coordinator {address} is not a live hc address') from exc
    if not isinstance(info, dict) or info.get('state') != 'live':
        raise ValueError(f'coordinator {address} is not live')
    if info.get('address') != address:
        raise ValueError(f'{address} is not a live hc address')


def check_terminal(address, ticket, worktree):
    if not re.fullmatch(r't[0-9a-z]+', address):
        raise ValueError('expected a live hc address for --terminal')
    try:
        info = json.loads(output('hc', 'get', address, '--json', stderr=subprocess.PIPE, timeout=10))
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ValueError(f'terminal {address} is not a live hc address') from exc
    if not isinstance(info, dict) or info.get('state') != 'live':
        raise ValueError(f'terminal {address} is not live')
    if info.get('address') != address:
        raise ValueError(f'{address} is not a live hc address')
    labels = info.get('labels') or {}
    if not isinstance(labels, dict):
        raise ValueError(f'invalid labels for terminal {address}')
    if labels.get('role') == 'issue-chat':
        raise ValueError(f'terminal {address} is an issue-chat, not a build')
    if labels.get('scratch') == '1':
        raise ValueError(f'terminal {address} is a scratch terminal')
    if labels.get('ticket') != ticket:
        raise ValueError(f'terminal {address} does not carry label ticket={ticket}')
    cwd = info.get('cwd')
    if not cwd or not worktree or Path(cwd).resolve() != Path(worktree).resolve():
        raise ValueError(f'terminal {address} cwd does not match worktree {worktree}')


def replace_terminal(text, old_terminal, new_terminal):
    kept = re.sub(r'^- (?:Previous terminal|Terminal): .*\n?', '', text, flags=re.M)
    if kept and not kept.endswith('\n'):
        kept += '\n'
    lines = []
    if old_terminal and old_terminal != new_terminal:
        lines.append(f'- Previous terminal: {old_terminal}\n')
    lines.append(f'- Terminal: {new_terminal}\n')
    return kept + ''.join(lines)


def record_terminal(record, text, old_terminal, new_terminal):
    updated = replace_terminal(text, old_terminal, new_terminal)
    record.seek(0)
    record.write(updated)
    record.truncate()
    record.flush()
    return updated


def check_recovery(text):
    if '\n' in text or '\r' in text:
        raise ValueError('recovery note must be single-line')
    cleaned = text.strip()
    if not cleaned:
        raise ValueError('recovery note must be non-empty')
    return cleaned


def update(ticket, *, model=None, coordinator=None, recovery=None, terminal=None):
    if not re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket):
        raise ValueError('invalid ticket')
    model_change = None
    additions = []
    if model is not None:
        model_change = check_model(model)
    if coordinator is not None:
        check_coordinator(coordinator)
        additions.append(('Switch coordinator', coordinator))
    if recovery is not None:
        additions.append(('Recovery', check_recovery(recovery)))
    if model_change is None and not additions and terminal is None:
        raise ValueError('specify at least one of --model, --coordinator, --terminal, or --recovery')
    loop = Path(output('docket', 'doc', 'path', 'loop', ticket, stderr=subprocess.PIPE, timeout=15))
    if not loop.exists():
        raise ValueError(f'no build recorded for {ticket}')
    with loop.open('r+') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        original = text = record.read()
        current = read(ticket, text)
        if os.fstat(record.fileno()).st_nlink != 1 or current.get('Tickets', '').split()[:1] != [ticket]:
            raise ValueError(f'inspect existing build: {loop}')
        if terminal is not None:
            if current.get('Author') == 'coordinator':
                raise ValueError('coordinator change: cannot record a terminal')
            check_terminal(terminal, ticket, current.get('Worktree'))
        writes = []
        if model_change is not None:
            harness, name = model_change
            if harness != 'pi' or model.startswith('pi:') or current.get('Harness', 'pi') != 'pi':
                writes.append(('Switch harness', harness))
            writes.append(('Switch model', name))
        writes.extend(additions)
        if terminal is not None:
            old_terminal = (current.get('Terminal') or '').split()
            old_addr = old_terminal[0] if old_terminal else None
            if old_addr == terminal:
                old_addr = current.get('Previous terminal')
            text = replace_terminal(text, old_addr, terminal)
        text = shorten_path_lines(text)
        extra = ('\n' if text and not text.endswith('\n') else '') + ''.join(
            f'- {key}: {value}\n' for key, value in writes)
        if text == original:
            record.write(extra)
        else:
            record.seek(0)
            record.write(text + extra)
            record.truncate()
        record.flush()


STAGE_LOG_PREFIX = '- Stage log: '
RUNNER_LOG_PREFIX = '- Runner: '
SCORES_PREFIX = '- Scores: '
PHASE1_BUILDS = 10  # docs/specs/factory.md decision 6
TALLY_WINDOW = 5    # the last builds that must have no off-graph step
PHASE_W_BUILDS = 10  # docs/specs/factory-runner.md decision 29
PHASE_W_WINDOW = 5


class StageGraph(NamedTuple):
    stages: frozenset
    edges: dict
    wildcard: frozenset
    events: tuple
    design_gates: dict
    ticket_labels: dict


def _targets(to):
    if isinstance(to, str):
        return [to]
    if isinstance(to, list):
        return [edge['stage'] for edge in to if isinstance(edge, dict) and isinstance(edge.get('stage'), str)]
    return []


def _check_factory():
    # Imported lazily: the other dispatch scripts import this module and never need the factory.
    checks = str(REPO / 'scripts')
    if checks not in sys.path:
        sys.path.append(checks)
    import check_factory
    return check_factory


def stage_graph(factory_dir=FACTORY_DIR):
    """Read the transitions and events from the factory; the factory is validated first."""
    check_factory = _check_factory()
    errors = check_factory.check_factory(str(factory_dir))
    if errors:
        raise ValueError('factory invalid: ' + '; '.join(errors))
    manifest = check_factory.parse_yaml_mapping(
        (Path(factory_dir) / 'factory.yaml').read_text(encoding='utf-8'))
    blueprint = manifest['blueprint']
    stages = blueprint['stages']
    edges = {'start': frozenset(_targets(blueprint['start']['to']))}
    design_gates = {}
    ticket_labels = {}
    for name, stage in stages.items():
        to = stage.get('to')
        edges[name] = frozenset(_targets(to))
        if isinstance(to, list):
            for edge in to:
                house_edge = edge.get('x-house')
                if isinstance(house_edge, dict) and isinstance(house_edge.get('ticketLabel'), str):
                    ticket_labels[name, edge['stage']] = house_edge['ticketLabel']
        for gname, gate in (stage.get('gates') or {}).items():
            if isinstance(gate, dict) and gate.get('x-approval') == 'design':
                design_gates[name] = gname
    house = manifest.get('x-house') or {}
    abandon = house.get('abandon') or {}
    to = abandon.get('to')
    wildcard = frozenset([to]) if abandon.get('from') == '*' and isinstance(to, str) else frozenset()
    return StageGraph(frozenset(stages), edges, wildcard, tuple(house.get('stageEvents') or ()),
                      design_gates, ticket_labels)


def classify(graph, frm, to, *, labels=()):
    required = graph.ticket_labels.get((frm, to))
    if required is not None and required not in labels:
        return 'off-graph'
    if to in graph.edges.get(frm, frozenset()):
        return 'allowed'
    if frm != 'start' and to in graph.wildcard:
        return 'allowed'
    return 'off-graph'


def utc_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def parse_stage_log(text):
    return [json.loads(line[len(STAGE_LOG_PREFIX):])
            for line in text.splitlines() if line.startswith(STAGE_LOG_PREFIX)]


def parse_runner_log(text):
    """Read Runner records in file order, independently of the stage log."""
    return [json.loads(line[len(RUNNER_LOG_PREFIX):])
            for line in text.splitlines() if line.startswith(RUNNER_LOG_PREFIX)]


def current_stage(entries):
    for entry in reversed(entries):
        if entry.get('kind') == 'stage':
            return entry['to']
    return None


def score_config(factory_dir=FACTORY_DIR):
    check = _check_factory()
    manifest = check.parse_yaml_mapping((factory_dir / 'factory.yaml').read_text(encoding='utf-8'))
    errors = []
    config = check.scoring_config(manifest, errors)
    if errors:
        raise ValueError('; '.join(errors))
    return config


def build_stages(text):
    """Only the latest build: prepare keeps old stage logs but replaces the build fields."""
    entries = parse_stage_log(text)
    if not all(isinstance(entry, dict) for entry in entries):
        raise ValueError('Stage log entries must be JSON objects')
    stages = [entry for entry in entries if entry.get('kind') == 'stage']
    for index in range(len(stages) - 2, -1, -1):
        if stages[index].get('to') == 'end':
            return stages[index + 1:]
    return stages


def _publish_minutes(start, publish):
    try:
        times = [datetime.strptime(entry['at'], '%Y-%m-%dT%H:%M:%SZ') for entry in (start, publish)]
    except (KeyError, TypeError, ValueError):
        return None
    seconds = (times[1] - times[0]).total_seconds()
    return seconds / 60 if seconds >= 0 else None


def measure_scores(text, stages, sources):
    build = next((i for i, entry in enumerate(stages) if entry.get('to') == 'build'), None)
    publish = next((i for i, entry in enumerate(stages) if entry.get('to') == 'publish'), None)
    clean = minutes = None
    if build is not None and publish is not None and build < publish:
        clean = not any(entry.get('to') == 'correct'
                        or (entry.get('from'), entry.get('to')) == ('try-it', 'build')
                        for entry in stages[build + 1:publish])
        minutes = _publish_minutes(stages[build], stages[publish])
    # Legacy records may say e.g. "1 (round 2: review findings)".
    rounds = re.search(r'^- Fix rounds: ([0-9]+)(?: \([^\n]*\))?$', text, re.M)
    values = {
        'first_publish_no_fix': clean,
        'recorded_fix_rounds': int(rounds[1]) if rounds else None,
        'build_to_publish_minutes': minutes,
        'model_change_lines': len(re.findall(r'^- (?:Switch|Fallback) model: .+$', text, re.M)),
    }
    return {name: values[source] for name, source in sources.items()}


def append_scores(loop, ticket, branch):
    sources, _ = score_config()
    if not sources:
        return
    with loop.open('r+', encoding='utf-8') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        text = record.read()
        current = fields(text)
        tickets = current.get('Tickets', current.get('Ticket', ''))
        if (os.fstat(record.fileno()).st_nlink != 1 or tickets.split()[:1] != [ticket]
                or current.get('Branch') != branch):
            raise ValueError(f'inspect existing build: {loop}')
        if 'Scores' not in current:
            scores = measure_scores(text, build_stages(text), sources)
            if text and not text.endswith('\n'):
                record.write('\n')
            record.write(SCORES_PREFIX + json.dumps(scores) + '\n')


def _note(label, value):
    if value is None or '\n' in value or '\r' in value:
        raise ValueError(f'{label} must be single-line')
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f'{label} must be non-empty')
    return cleaned


def _ticket(ticket):
    if not re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket):
        raise ValueError('invalid ticket')
    return ticket


def _docket(*args):
    proc = subprocess.run(['docket', *args], text=True, capture_output=True, timeout=15)
    if proc.returncode:
        detail = (proc.stderr or proc.stdout).rstrip('\n')
        raise ValueError(f'docket {args[0]} failed: {detail}')
    return proc.stdout


def _docket_stage(ticket):
    return json.loads(_docket('show', ticket, '--json')).get('stage')


def _set_docket_stage(ticket, before, target):
    errors = []
    for attempt in range(2):
        try:
            _docket('stage', ticket, target)
            return
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            errors.append(str(exc))
            if not isinstance(exc, ValueError):
                break
        try:
            observed = _docket_stage(ticket)
        except (OSError, subprocess.SubprocessError, ValueError, AttributeError) as exc:
            errors.append(f'could not read docket stage back: {exc}')
            break
        if observed == target:
            return
        if observed != before:
            errors.append(f'docket stage changed from {before!r} to {observed!r}, not {target!r}')
            break
        if attempt == 0:
            time.sleep(2)
    raise ValueError('\n'.join(errors))


@contextmanager
def _locked_loop(ticket, *, legacy_ticket=False):
    loop = Path(_docket('doc', 'path', 'loop', ticket).strip())
    if not loop.exists():
        raise ValueError(f'no build recorded for {ticket}')
    with loop.open('a+', encoding='utf-8') as record:
        fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
        record.seek(0)
        text = record.read()
        labels = fields(text)
        tickets = labels.get('Tickets', labels.get('Ticket', '') if legacy_ticket else '')
        if os.fstat(record.fileno()).st_nlink != 1 or tickets.split()[:1] != [ticket]:
            raise ValueError(f'inspect existing build: {loop}')
        yield record, text


APPROVAL_ATTEMPT_PREFIX = '- Approval attempt: '


def pending_approval(text):
    """An integrate receipt only supersedes an earlier attempt at its exact pull and head."""
    pending = None
    for line in text.splitlines():
        if line.startswith(APPROVAL_ATTEMPT_PREFIX):
            entry = json.loads(line[len(APPROVAL_ATTEMPT_PREFIX):])
            pin = {'pull': entry['pull'], 'head': entry['head']}
            if entry['status'] == 'started':
                pending = pin
            elif entry['status'] == 'cleared' and pin == pending:
                pending = None
            else:
                raise ValueError('invalid Approval attempt line in loop.md')
        elif pending and line.startswith(STAGE_LOG_PREFIX):
            entry = json.loads(line[len(STAGE_LOG_PREFIX):])
            if ((entry.get('kind'), entry.get('from'), entry.get('to'), entry.get('graph'))
                    == ('stage', 'merge-approval', 'integrate', 'allowed')
                    and entry.get('evidence') == f"{pending['pull']} at {pending['head']}"):
                pending = None
    return pending


def _append_approval(record, text, pin, status):
    prefix = '\n' if text and not text.endswith('\n') else ''
    record.write(prefix + APPROVAL_ATTEMPT_PREFIX + json.dumps(dict(pin, status=status)) + '\n')
    record.flush()
    os.fsync(record.fileno())


def _interrupted_approval(record, pin):
    return ValueError(f"interrupted approval attempt for {pin['pull']} at {pin['head']}; inspect {record.name}")


def begin_approval(ticket, pull, head, *, already_merged):
    _ticket(ticket)
    with _locked_loop(ticket, legacy_ticket=True) as (record, text):
        pending = pending_approval(text)
        if pending:
            raise _interrupted_approval(record, pending)
        if already_merged:
            return None
        check_head(head)
        stage = current_stage(parse_stage_log(text))
        _append_approval(record, text, dict(pull=pull, head=head), 'started')
        return stage


def finish_approval(ticket, *, require_receipt=False):
    with _locked_loop(ticket, legacy_ticket=True) as (record, text):
        pending = pending_approval(text)
        if pending is None:
            os.fsync(record.fileno())  # The integrate row supersedes the marker; make it durable.
        elif require_receipt:
            raise _interrupted_approval(record, pending)
        else:
            _append_approval(record, text, pending, 'cleared')


def _append_entry(ticket, make_entry, *, make_check=None, existing_event=None):
    """Append under the loop lock, keeping a review check and its move in the same write.
    Confirm the docket stage before appending. If the append fails after docket moves,
    retry that move without setting docket again."""
    with _locked_loop(ticket) as (record, text):
        entries = parse_stage_log(text)
        current = current_stage(entries)
        docket_stage = _docket_stage(ticket)
        entry = make_entry(current)
        half_written = entry['kind'] == 'stage' and docket_stage == entry['to']
        if entries and docket_stage != current and not half_written:
            hint = ''
            if isinstance(docket_stage, str) and docket_stage:
                hint = (f'; if a change to {docket_stage} was half written, finish it first: '
                        f'loop_record.py stage {ticket} --to {docket_stage} --reason R --evidence E --foreman ADDR')
            raise ValueError(f'docket stage {docket_stage!r} does not match last logged stage {current!r}{hint}')
        if existing_event:
            prior = existing_event(entries, entry)
            if prior is not None:
                return prior
        new_entries = [make_check(current), entry] if make_check else [entry]
        if entry['kind'] == 'stage' and not (entries and half_written):
            _set_docket_stage(ticket, docket_stage, entry['to'])
        prefix = '\n' if text and not text.endswith('\n') else ''
        record.write(prefix + ''.join(STAGE_LOG_PREFIX + json.dumps(e) + '\n' for e in new_entries))
        record.flush()
    return entry


# The moves that say "the gate passed" and "the review is clean" for the branch head they were made at
# (docs/specs/merge-types.md, decision 10). Only these carry `head`; an entry without it still parses.
HEAD_MOVES = frozenset({('build', 'review'), ('review', 'publish')})
PULL_PIN_MOVE = ('publish', 'merge-approval')


def check_pull_pin(pin, evidence):
    if (not isinstance(pin, dict) or pin.keys() != {'pull', 'head', 'target', 'base'}
            or not all(isinstance(value, str) for value in pin.values())):
        raise ValueError('pull pin needs pull, head, target and base strings')
    if not re.fullmatch(r'https://github.com/[\w.-]+/[\w.-]+/pull/[1-9][0-9]*', pin['pull']):
        raise ValueError('pull pin needs a GitHub pull URL')
    if not all(re.fullmatch(r'[0-9a-f]{40}', pin[key]) for key in ('head', 'base')):
        raise ValueError('pull pin needs full 40-character head and base SHAs')
    if _note('pull pin target', pin['target']) != pin['target']:
        raise ValueError('pull pin target must not have surrounding whitespace')
    if evidence != f"{pin['pull']} at {pin['head']}":
        raise ValueError('pull pin pull and head must match the evidence')


def record_stage(ticket, to, *, reason, evidence, foreman, head=None, review=None, pull_pin=None):
    """Log a move and its optional review verdict. Refuse a second consecutive end.
    `head` is the full branch SHA; only HEAD_MOVES put it on the move itself.
    `pull_pin` captures the published pull and base on PULL_PIN_MOVE."""
    _ticket(ticket)
    if head is not None and not re.fullmatch(r'[0-9a-f]{40}', head):
        raise ValueError('head must be a full 40-character commit SHA')
    graph = stage_graph()
    if to != 'end' and to not in graph.stages:
        raise ValueError(f'unknown stage {to!r}')
    reason, evidence = _note('reason', reason), _note('evidence', evidence)
    if pull_pin is not None:
        check_pull_pin(pull_pin, evidence)
    check_coordinator(foreman)

    def make(current):
        if current == to == 'end':
            raise ValueError(f'{ticket}: end is already logged')
        # A ticket's loop keeps every build's log; a stage after end starts its next build.
        frm = 'start' if current in (None, 'end') else current
        labels = json.loads(_docket('show', ticket, '--json'))['labels'] if (frm, to) in graph.ticket_labels else ()
        entry = {'at': utc_now(), 'kind': 'stage', 'from': frm, 'to': to, 'graph': classify(graph, frm, to, labels=labels),
                 'reason': reason, 'evidence': evidence, 'foreman': foreman}
        if to == 'build' and entry['graph'] == 'allowed' and frm in graph.design_gates:
            entry['gate'] = graph.design_gates[frm]
        if head is not None and (frm, to) in HEAD_MOVES:
            entry['head'] = head
        if pull_pin is not None:
            if (frm, to) != PULL_PIN_MOVE:
                raise ValueError('pull pin belongs on publish -> merge-approval')
            entry['pull_pin'] = pull_pin
        return entry
    make_check = None
    if review is not None:
        result, path = review
        make_verdict = _check_entry('review', head=head, result=result, evidence=path, foreman=foreman)

        def make_check(current):
            if not review_transition(current, to, result):
                raise ValueError(f'cannot record review {result} on {current!r} -> {to!r}')
            return make_verdict(current)
    return _append_entry(ticket, make, make_check=make_check)


# docs/specs/factory-runner.md, decision 22
HOLD_CAUSES = ('missing-rule', 'timeout', 'result-unknown', 'agent-failed', 'launch-failed',
               'install-failed', 'usage-limit', 'rebuild', 'owner')
RECOVERY_OUTCOMES = ('resume', 'owner', 'abandon')
EVENT_DETAILS = {'hold': ('cause', 'state', 'fact', 'recovery'), 'recovery': ('outcome', 'resume_at'),
                 'hold-recovery': ('hold_index', 'recovery')}


def _link_hold(holds, receipt):
    index = receipt['hold_index']
    if type(index) is not int or index not in holds:
        raise ValueError(f'no earlier hold at stage-log index {index!r}')
    prior = holds[index].get('recovery')
    address = receipt['recovery']
    if prior is not None and prior != address:
        raise ValueError(f'hold at stage-log index {index} already names {prior}')
    holds[index] = dict(holds[index], recovery=address)


def _hold_receipts(entries):
    holds, receipts = {}, {}
    for index, entry in enumerate(entries, 1):
        if entry.get('kind') != 'event':
            continue
        if entry['event'] == 'hold':
            holds[index] = entry
        elif entry['event'] == 'hold-recovery':
            _link_hold(holds, entry)
            receipts[entry['hold_index']] = entry
    return holds, receipts


def read_holds(text):
    """Return holds keyed by one-based Stage log index, with recovery receipts applied."""
    holds, _ = _hold_receipts(parse_stage_log(text))
    return holds


def _existing_hold_recovery(entries, entry):
    holds, receipts = _hold_receipts(entries)
    _link_hold(holds, entry)
    return receipts.get(entry['hold_index'])


def record_event(ticket, event, *, foreman, reason=None, evidence=None, **details):
    """Append one event without moving the docket stage."""
    _ticket(ticket)
    graph = stage_graph()
    if event not in graph.events:
        raise ValueError(f'unknown event {event!r}; expected one of {", ".join(graph.events)}')
    unexpected = details.keys() - set(EVENT_DETAILS.get(event, ()))
    if unexpected:
        raise ValueError(f'unexpected fields for {event}: {", ".join(sorted(unexpected))}')
    fields = {key: _note(key, value) for key, value in details.items()}
    required = ['reason', 'evidence']
    if event == 'hold':
        cause = fields.get('cause')
        if cause is not None and cause not in HOLD_CAUSES:
            raise ValueError(f'unknown hold cause {cause!r}; expected one of {", ".join(HOLD_CAUSES)}')
        required = ['cause', 'state', 'fact']
    if event == 'recovery':
        outcome = fields.get('outcome')
        if outcome is not None and outcome not in RECOVERY_OUTCOMES:
            raise ValueError(f'unknown recovery outcome {outcome!r}; expected one of {", ".join(RECOVERY_OUTCOMES)}')
        required.append('outcome')
        if outcome == 'resume':
            required.append('resume_at')
        elif 'resume_at' in fields:
            raise ValueError('resume_at is only for recovery outcome resume')
    if event == 'hold-recovery':
        required = ['hold_index', 'recovery']
    for key, value in (('reason', reason), ('evidence', evidence)):
        if value is not None:
            fields[key] = _note(key, value)
    missing = [key for key in required if key not in fields]
    if missing:
        raise ValueError(f'{event} event requires {", ".join(missing)}')
    existing_event = None
    if event == 'hold-recovery':
        if not re.fullmatch(r'[1-9][0-9]*', fields['hold_index']):
            raise ValueError('--hold-index must be a positive Stage log index')
        if not re.fullmatch(r'[A-Za-z0-9][\w./:-]*', fields['recovery']):
            raise ValueError('--recovery must be an hc address')
        fields['hold_index'] = int(fields['hold_index'])
        existing_event = _existing_hold_recovery
    check_coordinator(foreman)

    def make(current):
        return {'at': utc_now(), 'kind': 'event', 'event': event, 'stage': current,
                'foreman': foreman, **fields}
    return _append_entry(ticket, make, existing_event=existing_event)


# docs/specs/factory-runner.md, decision 23
RUNNER_FIELDS = {
    'watch': {'entry_at': str, 'from': str, 'coordinator_to': str, 'runner_to': (str, type(None)),
              'agree': bool, 'facts': list, 'runner_version': str, 'factory_digest': str},
    'watch_skipped': {'stage_index': int, 'table_digest': str, 'live_digest': str, 'reason': str},
    'agent': {'worker': str, 'harness': str, 'model': str, 'terminal': str, 'round': int,
              'head': str, 'inputs': list},
    'result': {'worker': str, 'path': str, 'outcome': str},
    'relay_attempt': {'relay_id': str, 'terminal': str},
    'relay_delivered': {'relay_id': str, 'terminal': str},
}

RUNNER_OPTIONAL_FIELDS = {'result': {'digest': str, 'question_id': str}}

RELAY_TRANSITIONS = {
    ('unsent', 'relay_attempt'): 'ambiguous',
    ('ambiguous', 'relay_delivered'): 'delivered',
}
RELAY_KINDS = frozenset(kind for _, kind in RELAY_TRANSITIONS)


def _check_runner_fields(kind, details):
    schema = RUNNER_FIELDS.get(kind)
    if schema is None:
        raise ValueError(f'unknown runner kind {kind!r}; expected one of {", ".join(RUNNER_FIELDS)}')
    if not isinstance(details, dict):
        raise ValueError(f'{kind} runner fields must be a JSON object')
    missing = schema.keys() - details.keys()
    if missing:
        raise ValueError(f'{kind} runner record requires {", ".join(sorted(missing))}')
    optional = RUNNER_OPTIONAL_FIELDS.get(kind, {})
    unexpected = details.keys() - schema.keys() - optional.keys()
    if unexpected:
        raise ValueError(f'unexpected fields for {kind}: {", ".join(sorted(unexpected))}')
    present_fields = {**schema, **{key: optional[key] for key in optional.keys() & details.keys()}}
    for key, expected in present_fields.items():
        types = expected if isinstance(expected, tuple) else (expected,)
        if type(details[key]) not in types:
            raise ValueError(f'{kind} runner field {key} must be {" or ".join(t.__name__ for t in types)}')
    if kind == 'watch_skipped':
        if details['stage_index'] < 0:
            raise ValueError('watch_skipped stage_index must be non-negative')
        for key in ('table_digest', 'live_digest'):
            if not re.fullmatch(r'[0-9a-f]{64}', details[key]):
                raise ValueError(f'watch_skipped {key} must be 64 lowercase hexadecimal characters')
        if details['table_digest'] == details['live_digest']:
            raise ValueError('watch_skipped digests must differ')
        _note('reason', details['reason'])
    if kind == 'result':
        if 'digest' in details and not re.fullmatch(r'[0-9a-f]{64}', details['digest']):
            raise ValueError('result runner field digest must be 64 lowercase hex digits')
        if 'question_id' in details:
            from validate_result import DOCKET_QUESTION_ID
            if not DOCKET_QUESTION_ID.fullmatch(details['question_id']):
                raise ValueError('result runner field question_id must be a Docket question ID')


def _replay_relays(entries):
    relays = {}
    for entry in entries:
        kind = entry['kind']
        if kind not in RELAY_KINDS:
            continue
        _check_runner_fields(kind, {key: value for key, value in entry.items() if key not in ('at', 'kind')})
        relay_id, terminal = entry['relay_id'], entry['terminal']
        for key in ('relay_id', 'terminal'):
            if _note(key, entry[key]) != entry[key]:
                raise ValueError(f'{key} must not have surrounding whitespace')
        state, target = relays.get(relay_id, ('unsent', None))
        next_state = RELAY_TRANSITIONS.get((state, kind))
        if next_state is None:
            raise ValueError(f'{relay_id}: cannot record {kind} when relay is {state}')
        if target is not None and terminal != target:
            raise ValueError(f'{relay_id}: relay terminal does not match attempt')
        relays[relay_id] = next_state, terminal
    return relays


def relay_status(text, relay_id):
    """Replay receipts for a logical answer; invalid history raises rather than authorizing a send."""
    return _replay_relays(parse_runner_log(text)).get(relay_id, ('unsent', None))[0]


def record_runner(ticket, kind, details):
    """Append one runner fact without reading or updating the docket stage."""
    _ticket(ticket)
    _check_runner_fields(kind, details)
    if kind == 'result':
        details = dict(details, path=home_relative(details['path']))
    elif kind == 'agent':
        details = dict(details, inputs=[home_relative(path) if isinstance(path, str) else path
                                        for path in details['inputs']])
    relay = kind in RELAY_KINDS
    with _locked_loop(ticket) as (record, text):
        entry = {'at': utc_now(), 'kind': kind, **details}
        if relay:
            _replay_relays([*parse_runner_log(text), entry])
        line = RUNNER_LOG_PREFIX + json.dumps(entry, allow_nan=False) + '\n'
        record.write(('\n' if text and not text.endswith('\n') else '') + line)
        record.flush()
        if relay:
            os.fsync(record.fileno())
    return entry


REVIEW_EXITS = {
    'pass': frozenset({('review', 'publish'), ('review', 'try-it')}),
    'findings': frozenset({('review', 'correct'), ('try-it', 'build')}),
    'sent-back': frozenset({('review', 'build'), ('try-it', 'build')}),
}
CHECK_RESULTS = {'gate': ('pass', 'fail'), 'review': tuple(REVIEW_EXITS)}


def review_transition(frm, to, result):
    return (frm, to) in REVIEW_EXITS[result]


def check_head(head):
    if not isinstance(head, str) or not re.fullmatch(r'[0-9a-f]{40}', head):
        raise ValueError('check needs a full 40-character commit SHA')


def _check_entry(check, *, head, result, evidence, foreman, tested=None):
    check_head(head)
    if result not in CHECK_RESULTS.get(check, ()):
        raise ValueError(f'invalid {check} result {result!r}')
    if tested is not None:
        check_head(tested)
        if check != 'gate' or result != 'pass':
            raise ValueError('only a passing gate check can carry a tested head')
    evidence = _note('evidence', evidence)

    def make(current):
        if current is None:
            raise ValueError('cannot record a check without a logged stage')
        entry = {'at': utc_now(), 'kind': 'check', 'check': check, 'head': head, 'result': result,
                 'stage': current, 'foreman': foreman, 'evidence': evidence}
        if tested is not None and tested != head:
            entry['tested'] = tested
        return entry
    return make


def record_check(ticket, check, *, head, result, evidence, foreman, tested=None):
    """Append a gate run or review verdict without moving the stage."""
    _ticket(ticket)
    make = _check_entry(check, head=head, result=result, evidence=evidence, foreman=foreman, tested=tested)
    check_coordinator(foreman)
    return _append_entry(ticket, make)


def _watch_by_stage(stages, watches):
    """Match the decision-23 watch fields to stage moves, not Runner append times."""
    keys = [(stage.get('at'), stage.get('from'), stage.get('to')) for stage in stages]
    indexes = defaultdict(list)
    for index, key in enumerate(keys):
        indexes[key].append(index)
    observed = {}
    for watch in watches:
        key = (watch['entry_at'], watch['from'], watch['coordinator_to'])
        fact = next((fact for fact in watch['facts']
                     if isinstance(fact, str) and fact.startswith('stage log index ')), None)
        if fact is None:
            matches = indexes.get(key, ())
            if len(matches) != 1:
                continue
            index, = matches
        else:
            match = re.fullmatch(r'stage log index ([0-9]+)', fact)
            if not match:
                continue
            index = int(match[1])
            if not (index < len(keys) and keys[index] == key):
                continue
        # A second watch of the same move cannot erase a recorded disagreement.
        observed[index] = observed.get(index, True) and watch['agree'] is True
    return observed


def _attempt_logs(entries):
    log = []
    for entry in entries:
        if log and entry.get('kind') == 'stage' and entry.get('from') == 'start':
            yield log
            log = []
        log.append(entry)
    if log:
        yield log


def _watched_builds(ticket, entries, stages, watches):
    # Acceptance 11: "Every coordinator stage change in a followed skills build has a `watch` line".
    observed = _watch_by_stage(stages, watches)
    offset = 0
    for attempt, log in enumerate(_attempt_logs(entries)):
        moves = [entry for entry in log if entry.get('kind') == 'stage']
        watched = [i for i in range(offset, offset + len(moves)) if i in observed]
        offset += len(moves)
        if not watched:
            continue
        followed = (moves[0]['from'] == 'start' and moves[0]['to'] == 'select'
                    and moves[-1]['to'] == 'end' and len(watched) == len(moves)
                    and all(left['to'] != 'end' and left['to'] == right['from']
                            for left, right in zip(moves, moves[1:])))
        yield {'order': (stages[watched[-1]]['at'], ticket, attempt), 'followed': followed,
               'agree': all(observed[i] for i in watched), 'log': log}


def _review_second(at):
    if not isinstance(at, str):
        return None
    # Strip fractional seconds before parsing; Python 3.9 only accepts certain precisions.
    match = re.fullmatch(r'(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:[.,]\d+)?(Z|[+-]\d\d:\d\d)', at)
    if not match:
        return None
    clock, zone = match.groups()
    try:
        return datetime.fromisoformat(clock + ('+00:00' if zone == 'Z' else zone))
    except ValueError:
        return None


def _audit_reviews(builds):
    # Acceptance 14: "each review has its own entry time, and no review exit shares a second
    # with review entry". Foreman counts exits without a timed entry in the missing total too.
    entries = missing = same_second = 0
    for build in builds:
        seen = set()
        entered = None
        for row in build['log']:
            if row.get('kind') != 'stage' or 'review' not in (row.get('from'), row.get('to')):
                continue
            at = _review_second(row.get('at'))
            if row['from'] == 'review':
                missing += entered is None
                same_second += entered is not None and entered == at
                entered = None
            if row['to'] == 'review':
                entries += 1
                missing += at is None or at in seen
                seen.add(at)
                entered = at
    return {'entries': entries, 'missing_or_repeated_entries': missing, 'same_second_exits': same_second,
            'violations': missing + same_second}


def _phase_w(watched):
    # Decision 29: "followed 10 skills builds from select to end and agreed on every stage change
    # in the last 5. A disagreement is filed as a ticket and resets the count of 5."
    watched.sort(key=lambda build: build['order'])
    followed = streak = 0
    for build in watched:
        followed += build['followed']
        if not build['agree']:
            streak = 0
        elif build['followed']:
            streak = min(streak + 1, PHASE_W_WINDOW)
    # Acceptance 14: "In the last 5 watched builds ... Each recovery, fallback or hold that
    # happens is logged." Include attempts watched only in part, but not unwatched attempts.
    last = watched[-PHASE_W_WINDOW:]
    events = dict.fromkeys(('recovery', 'fallback', 'hold'), 0)
    for build in last:
        for row in build['log']:
            event = row.get('event')
            if row.get('kind') == 'event' and event in events:
                events[event] += 1
    return {'followed_builds': followed, 'agreed_streak': streak,
            'bar_met': followed >= PHASE_W_BUILDS and streak == PHASE_W_WINDOW,
            'last5': {'reviews': _audit_reviews(last), 'events': events}}


def tally(paths):
    """Phase-1 progress over loop records, plus Phase W measures when watch rows exist."""
    builds = []
    watch = {'agree': 0, 'disagree': 0, 'no_row': []}
    not_comparable = 0
    watched = []
    for path in map(Path, paths):
        text = path.read_text(encoding='utf-8')
        ticket = path.parent.name
        watches = []
        for entry in parse_runner_log(text):
            if entry['kind'] == 'watch_skipped':
                not_comparable += 1
                continue
            if entry['kind'] != 'watch':
                continue
            watches.append(entry)
            watch['agree' if entry['agree'] else 'disagree'] += 1
            if entry['runner_to'] is None:
                watch['no_row'].append({'ticket': ticket, **entry})
        entries = parse_stage_log(text)
        stages = [e for e in entries if e.get('kind') == 'stage']
        if watches:
            watched.extend(_watched_builds(ticket, entries, stages, watches))
        if not stages:
            continue
        first = stages[0]
        builds.append({
            'ticket': ticket,
            'first_at': first['at'],
            'whole_flow': first['from'] == 'start' and first['to'] == 'select'
            and any(e['to'] == 'close-out' for e in stages),
            'off_graph': sum(1 for e in stages if e['graph'] == 'off-graph'),
        })
    builds.sort(key=lambda b: (b['first_at'], b['ticket']))
    last = builds[-TALLY_WINDOW:]
    summary = {
        'builds': len(builds),
        'whole_flow': sum(1 for b in builds if b['whole_flow']),
        'off_graph_steps': sum(b['off_graph'] for b in builds),
        'off_graph_builds': sum(1 for b in builds if b['off_graph']),
        'last5': {'builds': len(last),
                  'clean': len(last) == TALLY_WINDOW and all(b['off_graph'] == 0 for b in last)},
    }
    if not_comparable:
        watch['not_comparable'] = not_comparable
    if watch['agree'] or watch['disagree'] or not_comparable:
        summary['watch'] = watch
    if watch['agree'] or watch['disagree']:
        summary['phase_w'] = _phase_w(watched)
    return summary


def tally_text(summary):
    last = summary['last5']
    lines = [
        f"builds with a stage log: {summary['builds']}",
        f"whole flow (select through close-out): {summary['whole_flow']} of {PHASE1_BUILDS}",
        f"off-graph steps: {summary['off_graph_steps']} in {summary['off_graph_builds']} builds",
        f"last 5 builds clean: {'yes' if last['clean'] else 'no'} ({last['builds']} of {TALLY_WINDOW} available)",
    ]
    if 'watch' in summary:
        watch = summary['watch']
        lines.append(f"runner watch: {watch['agree']} agree, {watch['disagree']} disagree "
                     f"({len(watch['no_row'])} with no matching row)")
        if 'not_comparable' in watch:
            lines.append(f"runner watch skipped: {watch['not_comparable']} not comparable")
    if 'phase_w' in summary:
        phase = summary['phase_w']
        streak = phase['agreed_streak']
        reviews = phase['last5']['reviews']
        events = phase['last5']['events']
        lines.extend([
            f"followed from select to end: {phase['followed_builds']} of {PHASE_W_BUILDS}",
            f"last {PHASE_W_WINDOW} agreed: {'yes' if streak == PHASE_W_WINDOW else 'no'} "
            f"({streak} of {PHASE_W_WINDOW} consecutive followed builds)",
            f"Phase W bar: {'met' if phase['bar_met'] else 'not met'}",
            f"last {PHASE_W_WINDOW} watched builds — reviews: {reviews['entries']} entries, "
            f"{reviews['missing_or_repeated_entries']} missing or repeated entry times, "
            f"{reviews['same_second_exits']} same-second exits ({reviews['violations']} violations)",
            f"last {PHASE_W_WINDOW} watched builds — events: "
            f"{events['recovery']} recovery, {events['fallback']} fallback, {events['hold']} hold",
        ])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    upd = commands.add_parser('update', help='append a model switch, coordinator change, terminal replacement or recovery note')
    upd.add_argument('ticket')
    upd.add_argument('--model', help='provider/model listed by pi --list-models, or agy:model listed by agy models')
    upd.add_argument('--coordinator', help='live hc address of the coordinator')
    upd.add_argument('--terminal', help='live hc address of the build terminal')
    upd.add_argument('--recovery', help='single-line recovery or error note')
    stg = commands.add_parser('stage', help='log a stage change and set the docket stage')
    stg.add_argument('ticket')
    stg.add_argument('--to', required=True, help='factory stage name, or end to abandon')
    stg.add_argument('--reason', required=True)
    stg.add_argument('--evidence', required=True)
    stg.add_argument('--foreman', required=True, help='live hc address of the foreman')
    stg.add_argument('--head', help='full SHA for a review check or a head-bound stage move')
    stg.add_argument('--review-result', choices=CHECK_RESULTS['review'])
    stg.add_argument('--review-evidence')
    stg.add_argument('--pull-pin', type=json.loads, metavar='JSON', help='publication pin for recovery')
    evt = commands.add_parser('event', help='append a stage-log event')
    evt.add_argument('ticket')
    evt.add_argument('event', nargs='?', help='hold, hold-recovery, recovery, fallback or needs-coordinator')
    evt.add_argument('--event', dest='legacy_event', help=argparse.SUPPRESS)
    evt.add_argument('--reason')
    evt.add_argument('--evidence')
    evt.add_argument('--foreman', default=os.environ.get('HC_TERMINAL_ID', ''),
                     help='live hc address of the foreman (default: current terminal)')
    for key in dict.fromkeys(key for keys in EVENT_DETAILS.values() for key in keys):
        evt.add_argument('--' + key.replace('_', '-'),
                         help='one-based Stage log row of the hold' if key == 'hold_index' else None)
    run = commands.add_parser('runner', help='append a runner record: ' + ', '.join(RUNNER_FIELDS))
    run.add_argument('ticket')
    run.add_argument('kind')
    run.add_argument('fields', metavar='JSON', type=json.loads, help='JSON object of fields for this kind')
    tal = commands.add_parser('tally', help='stage progress and Phase W measures over loop records')
    tal.add_argument('--json', action='store_true', help='emit the summary as JSON')
    tal.add_argument('paths', nargs='*', help='loop.md files; default builds/*/loop.md')
    args = parser.parse_args()
    if Path.cwd().resolve() != main_checkout(Path.cwd()):
        raise ValueError('run from the ticket repo main checkout')
    if args.command == 'update':
        update(args.ticket, model=args.model, coordinator=args.coordinator,
               recovery=args.recovery, terminal=args.terminal)
    elif args.command == 'stage':
        review = None
        if args.review_result is not None or args.review_evidence is not None:
            if args.review_result is None or args.review_evidence is None:
                raise ValueError('give --review-result and --review-evidence together')
            review = (args.review_result, args.review_evidence)
        entry = record_stage(args.ticket, args.to, reason=args.reason, evidence=args.evidence,
                             foreman=args.foreman, head=args.head, review=review, pull_pin=args.pull_pin)
        print(f"{args.ticket}: {entry['from']} -> {entry['to']} ({entry['graph']})")
    elif args.command == 'event':
        if bool(args.event) == bool(args.legacy_event):
            evt.error('specify one positional event name')
        if args.legacy_event in ('hold', 'recovery'):
            evt.error(f'--event {args.legacy_event} is no longer accepted; use '
                      f'loop_record.py event {args.ticket} {args.legacy_event}')
        details = {key: getattr(args, key) for keys in EVENT_DETAILS.values() for key in keys
                   if getattr(args, key) is not None}
        entry = record_event(args.ticket, args.event or args.legacy_event, reason=args.reason,
                             evidence=args.evidence, foreman=args.foreman, **details)
        print(f"{args.ticket}: {entry['event']} at {entry['stage']}")
    elif args.command == 'runner':
        entry = record_runner(args.ticket, args.kind, args.fields)
        print(f"{args.ticket}: runner {entry['kind']}")
    elif args.command == 'tally':
        paths = [Path(p) for p in args.paths] or sorted(Path('builds').glob('*/loop.md'))
        summary = tally(paths)
        print(json.dumps(summary) if args.json else tally_text(summary))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        print(f'loop_record: {exc}', file=sys.stderr)
        sys.exit(2)
