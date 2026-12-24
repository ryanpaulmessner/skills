#!/usr/bin/env python3
"""File a single owner ask from chat, coordinator or closeout."""
import argparse
from contextlib import contextmanager, suppress
import fcntl
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docket_query

ASK_LOCK_TIMEOUT = 60
GIT_LOCK_TIMEOUT = 5
HOLDER_COMMAND = re.compile(r'[\w.-]{1,80}(?: [a-z][a-z-]{0,39})?', re.ASCII)


def ask_lock_timeout():
    raw = os.getenv('DISPATCH_ASK_LOCK_TIMEOUT')
    if raw is None:
        return ASK_LOCK_TIMEOUT
    timeout = float(raw)
    if not math.isfinite(timeout) or timeout < 0:
        raise ValueError('DISPATCH_ASK_LOCK_TIMEOUT must be a non-negative number')
    return timeout


def checkout_lock():
    return repo_lock('dispatch-ask.lock', 'owner ask', ask_lock_timeout())


def git_lock(timeout=GIT_LOCK_TIMEOUT):
    # Git before registration/submission. Stop requests take only the ask lock.
    # A stable inode even for read-only records --list. Docket locks the
    # common directory itself, so never take that inode across its CLI.
    return repo_lock('objects', 'main checkout', timeout, directory=True)


@contextmanager
def record_git_holder(path):
    command = Path(sys.argv[0]).name or 'python'
    if len(sys.argv) > 1 and re.fullmatch(r'[a-z][a-z-]{0,39}', sys.argv[1]):
        command += ' ' + sys.argv[1]
    if not HOLDER_COMMAND.fullmatch(command):
        command = 'python'
    record = None
    cleanup = None
    try:
        with suppress(OSError):
            record = tempfile.NamedTemporaryFile(dir=path.parent, prefix=f'{path.name}.', delete=False)
            cleanup = Path(record.name)
            # The sidecar's own flock lets readers reject records left by crashed holders.
            fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
            record.write(json.dumps(dict(command=command, pid=os.getpid())).encode('ascii'))
            record.flush()
            os.replace(cleanup, path)
            cleanup = path
        yield
    finally:
        if cleanup is not None:
            with suppress(OSError):
                cleanup.unlink()
        if record is not None:
            with suppress(OSError):
                record.close()


def git_holder_suffix(path):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as record:
            if not stat.S_ISREG(os.fstat(record.fileno()).st_mode):
                return ''
            try:
                fcntl.flock(record, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                holder = json.loads(record.read(256))
                command, pid = holder['command'], holder['pid']
                if isinstance(command, str) and HOLDER_COMMAND.fullmatch(command) and type(pid) is int and pid > 0:
                    return f' (held by {command}, pid {pid})'
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return ''


@contextmanager
def repo_lock(name, purpose, timeout, *, directory=False):
    common = subprocess.check_output(['git', 'rev-parse', '--git-common-dir'], text=True).rstrip('\n')
    path = Path(common).absolute()/name
    holder = path.with_name('dispatch-git-holder')
    flags = os.O_RDONLY | os.O_DIRECTORY if directory else os.O_WRONLY | os.O_CREAT
    lock = os.open(path, flags | os.O_NOFOLLOW, 0o600)
    try:
        deadline = time.monotonic() + timeout
        waiting = False
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                remaining = deadline - time.monotonic()
                if remaining > 0:
                    if not waiting:
                        suffix = git_holder_suffix(holder) if directory else ''
                        print(f'waiting for {purpose} lock{suffix}', file=sys.stderr, flush=True)
                        waiting = True
                    time.sleep(min(0.05, remaining))
                if time.monotonic() >= deadline:
                    suffix = git_holder_suffix(holder) if directory else ''
                    raise TimeoutError(f'{purpose} lock busy after {timeout}s{suffix}; retry') from None
        if directory:
            with record_git_holder(holder):
                yield
        else:
            yield
    finally:
        os.close(lock)


def docket(*args):
    raw = subprocess.check_output(['docket', *args, '--json'], timeout=30)
    return json.loads(raw, object_pairs_hook=docket_query.unique_keys)


def rows(data):
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ValueError('invalid docket list')
    return data


def record_id(record):
    key = record['id']
    if type(key) is int and key > 0:  # Pull number from docket stalled.
        return str(key)
    if not isinstance(key, str) or not key or any(c.isspace() for c in key):
        raise ValueError('invalid owner ask id')
    return key


def open_for(record, ticket, field):
    if record.get('ticket') != ticket:
        return False
    if not isinstance(record[field], str) or not record[field]:
        raise ValueError(f'invalid owner ask {field}')
    return record[field] == 'open'


def has_github_remote():
    # Git expands insteadOf aliases. Check the host in both URL and scp syntax.
    remotes = subprocess.check_output(['git', 'remote', '-v'], text=True, timeout=30)
    for line in remotes.splitlines():
        _, url = line.split('\t', 1)
        if re.match(r'(?:[\w+.-]+://)?(?:[^/]*@)?github\.com[:/]', url, re.I):
            return True
    return False


def pending(ticket, waits, replace_owner):
    # A pull hold can mask in_review in the stalled report.
    if waits is not None and not isinstance(waits, str):
        raise ValueError('invalid hold target')
    if waits and waits.startswith('https://github.com/') and '/pull/' in waits:
        return [{'id': waits}]
    # An owner hold is itself listed as a step; retire replaces it.
    records = [s for s in rows(docket('step', 'list'))
               if open_for(s, ticket, 'state')
               and not (replace_owner and waits == 'owner' and f'-s-hold-{ticket}-' in s['id'])]
    records.extend(q for q in rows(docket('question', 'ls'))
                   if open_for(q, ticket, 'status'))
    if records:
        return records
    report = docket('stalled')
    if not isinstance(report['skipped'], list):
        raise ValueError('invalid skipped reads')
    for skip in report['skipped']:
        # Docket gives the same global skip for an absent forge and a failed read.
        if skip == 'Pull request read skipped.' and not has_github_remote():
            continue
        if isinstance(skip, dict):
            if skip['id'] != ticket:
                continue
            skip = skip['reason']
        if not isinstance(skip, str):
            raise ValueError('invalid skipped read')
        if 'pull request' in skip.lower():
            raise ValueError(skip)
    for row in rows(report['tickets']):
        if row['id'] == ticket and row['accounted']['kind'] == 'in_review':
            return [{'id': row['accounted']['pull']}]
    return []


def record_kind(record):
    if 'state' in record:
        return 'step'
    if 'status' in record:
        return 'question'
    return 'pull'


def norm(value):
    if not isinstance(value, str):
        return None
    text = value.strip()
    return text or None


def same_ask(kind, incoming, record):
    if record_kind(record) != kind:
        return False
    if kind == 'step':
        wanted = norm(incoming['instruction'])
        return wanted is not None and norm(record.get('instruction')) == wanted
    for key in ('kind', 'title', 'ask'):
        wanted = norm(incoming[key])
        if wanted is None or norm(record.get(key)) != wanted:
            return False
    return True


def file_or_reuse(ticket, create, *, matches=None, preflight=False, replace_owner=False):
    """Retire preflights every target, then repeats the check at write time."""
    with checkout_lock():
        holds = docket('hold', '--list')
        if not isinstance(holds, dict):
            raise ValueError('invalid holds')
        waits = holds[ticket]['waits_on'] if ticket in holds else None
        records = pending(ticket, waits, replace_owner)
        match = next((r for r in records if matches is None or matches(r)), None)
        if records and match is None:
            conflict_id = record_id(records[0])
            raise Conflict(f'{ticket}: reuse or finish {conflict_id} first', record=records[0])
        existing = record_id(match) if match is not None else None
        if preflight:
            return
        if replace_owner and waits == 'owner':
            subprocess.run(['docket', 'release', ticket], check=True, timeout=30)
        if existing:
            return 'reused', existing
        return 'filed', record_id(docket(*create))


class Conflict(ValueError):
    """Retire or CLI needs a specific ask but another one is pending."""

    def __init__(self, message, *, record=None):
        super().__init__(message)
        self.record = record


def require_step_machine(has_command, machine):
    if has_command and not (machine and machine.strip()):
        raise ValueError('for --copy or --run add --machine <name>, for example --machine work_mac')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=['question', 'step'])
    parser.add_argument('ticket')
    parser.add_argument('args', nargs=argparse.REMAINDER)
    a = parser.parse_args()
    if any(arg.split('=', 1)[0] == '--ticket' for arg in a.args):
        parser.error('supply the ticket only once, before docket arguments')
    if a.kind == 'step':
        if not a.args or a.args[0].startswith('-'):
            parser.error('step requires an instruction first')
        # Inspect only the command and machine; forward the original ordered sheet to docket.
        options = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
        options.add_argument('--copy')
        options.add_argument('--run')
        options.add_argument('--machine')
        step, _ = options.parse_known_args(a.args[1:])
        try:
            require_step_machine(step.copy is not None or step.run is not None, step.machine)
        except ValueError as exc:
            parser.error(str(exc))
        incoming = dict(instruction=a.args[0])
        create = ['step', 'create', a.args[0], '--ticket', a.ticket, *a.args[1:]]
    else:
        options = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
        options.add_argument('--kind')
        options.add_argument('--title')
        options.add_argument('--ask')
        question, _ = options.parse_known_args(a.args)
        incoming = dict(kind=question.kind, title=question.title, ask=question.ask)
        create = ['question', 'new', '--ticket', a.ticket, *a.args]

    matched_kind = None

    def matches(record):
        nonlocal matched_kind
        kind = record_kind(record)
        if kind == 'pull':
            matched_kind = 'pull'
            return True
        if same_ask(a.kind, incoming, record):
            matched_kind = kind
            return True
        return False

    try:
        status, ask_id = file_or_reuse(a.ticket, create, matches=matches)
    except Conflict as exc:
        open_id = record_id(exc.record)
        open_kind = record_kind(exc.record)
        print(
            f'refused: {a.ticket} already has open {open_kind} {open_id}; '
            f'withdraw it with `docket {open_kind} withdraw {open_id}`, '
            'then file one ask that covers both',
            file=sys.stderr,
        )
        return 2
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError) as exc:
        print(f'refused: {exc}', file=sys.stderr)
        return 1
    if status == 'reused' and matched_kind == 'pull':
        print(f'reused {ask_id} (new ask not filed; open pull request is the ask)')
    else:
        print(status, ask_id)
    return 0


if __name__ == '__main__':
    sys.exit(main())
