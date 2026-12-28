#!/usr/bin/env python3
"""Publish a build, install or retire it after merge, or publish coordinator records.

Real, wholly untracked .pi/ directories at any depth count as runtime state.
Publish leaves them alone; retire deletes them just before removing the worktree.
"""
import argparse
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
import fcntl
from fnmatch import fnmatchcase
from itertools import chain
import json
import math
import os
from pathlib import Path
import re
import runpy
import selectors
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

# python -I (as the Stop hook runs these) leaves the script's folder off the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ask
import branch_name
import instruct
import house_toml
import loop_record
import merge_queue
import worktree_sweep
from docket_query import config_path, query, unique_keys
from github_origin import origin_repo

SCRIPTS = Path(__file__).resolve().parent
SYNC = runpy.run_path(str(SCRIPTS / 'sync-main.py'))
LAUNCH = runpy.run_path(str(SCRIPTS / 'launch.py'))
document = LAUNCH['document']
clean_runtime_dirs = LAUNCH['clean_runtime_dirs']
FOOTER = '🤖 Generated with [Claude Code](https://claude.com/claude-code)'
DEFAULT_GATE_TIMEOUT = 1800
DEFAULT_ADMISSION_TIMEOUT = 7200
GATE_ADMISSION_FD = 'HOUSE_GATE_ADMISSION_FD'
CLOSEOUT_GIT_LOCK_TIMEOUT = 180
GATE_KILL_GRACE = 2
DEFAULT_MAX_BASE_MOVES = 3
HEAD_WAIT_SECONDS = 30
HEAD_POLL_SECONDS = 2


def positive_seconds(value):
    try:
        seconds = float(value)
    except ValueError as exc:
        raise ValueError('must be a positive number of seconds') from exc
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('must be a positive number of seconds')
    return seconds


def format_timeout(seconds):
    return f'{int(seconds)}s' if float(seconds).is_integer() else f'{seconds}s'


GATE_CANCEL_SIGNALS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
GATE_TRANSITIONS = {
    ('running', 'cancel'): ('draining', 'forward'),
    ('draining', 'grace expired'): ('killing', 'kill'),
    ('running', 'exited'): ('done', None),
    ('draining', 'exited'): ('done', None),
    ('killing', 'exited'): ('done', None),
    ('running', 'cancelled exit'): ('done', 'sweep'),
    ('draining', 'cancelled exit'): ('done', 'sweep'),
    ('killing', 'cancelled exit'): ('done', 'sweep'),
}


def gate_step(state, event):
    return GATE_TRANSITIONS.get((state, event), (state, None))


@contextmanager
def gate_signals(handler):
    with ExitStack() as restore:
        for signum in GATE_CANCEL_SIGNALS:
            restore.callback(signal.signal, signum, signal.signal(signum, handler))
        yield


def gate_group(pgid, signum):
    try:
        os.killpg(pgid, signum)
    except ProcessLookupError:
        return False
    except PermissionError:
        # macOS answers this for a group holding only exited, uncollected
        # processes. On Linux it can mean a live process we may not signal.
        if sys.platform != 'darwin':
            raise
        return False
    return True


def reap_gate_children(gate):
    """Reap exited children and return whether any children remain."""
    while True:
        try:
            pid, status = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            return False
        if pid == 0:
            return True
        if pid == gate.pid:
            # This supervisor is the sole waiter. Preserve the status for Popen.
            gate.returncode = os.waitstatus_to_exitcode(status)


def kill_gate_children(gate):
    # As each direct child dies, the subreaper adopts its surviving children,
    # including those in other sessions. Only signal PIDs we own and keep going
    # until waitpid (not the racy procfs listing) says no children remain.
    children = Path(f'/proc/self/task/{os.getpid()}/children')
    while reap_gate_children(gate):
        for pid in children.read_text().split():
            try:
                os.kill(int(pid), signal.SIGKILL)
            except ProcessLookupError:
                pass
        time.sleep(.025)


def supervise_gate(parent, command, locks, *, admission_fd=None):
    # This process sits outside both the caller and gate groups so it can
    # finish cancellation even when the caller's whole group is killed.
    cancelled = None

    def cancel(signum, _frame):
        nonlocal cancelled
        cancelled = cancelled or signum

    linux = sys.platform == 'linux'
    with gate_signals(cancel):
        if linux:
            import ctypes
            prctl = ctypes.CDLL(None, use_errno=True).prctl
            prctl.argtypes = (ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong)
            # Adopt orphaned gate children for reaping, and ask Linux to notify
            # us if the caller dies. Check for death before prctl armed it too.
            pr_set_child_subreaper, pr_set_pdeathsig = 36, 1
            for option, value in ((pr_set_child_subreaper, 1), (pr_set_pdeathsig, signal.SIGTERM)):
                if prctl(option, value, 0, 0, 0) == -1:
                    errno = ctypes.get_errno()
                    raise OSError(errno, os.strerror(errno))
        if cancelled or os.getppid() != parent:
            return 128 + (cancelled or signal.SIGTERM)
        # Only the caller clears this marker. An abruptly killed caller leaves
        # evidence even if we finish cleaning up before the next invocation.
        for fd in locks:
            os.write(fd, f'{os.getpid()}\n'.encode('ascii'))
        env = os.environ.copy()
        env.pop(GATE_ADMISSION_FD, None)
        pass_fds = ()
        if admission_fd is not None:
            env[GATE_ADMISSION_FD] = str(admission_fd)
            pass_fds = (admission_fd,)
        with subprocess.Popen(('sh', '-ec', command), start_new_session=True,
                              env=env, pass_fds=pass_fds) as gate:
            if admission_fd is not None:
                os.close(admission_fd)
            state, deadline = 'running', None
            while state != 'done':
                if linux:
                    reap_gate_children(gate)
                else:
                    gate.poll()
                if gate.returncode is not None and not gate_group(gate.pid, 0):
                    event = 'cancelled exit' if linux and cancelled else 'exited'
                elif deadline is not None and time.monotonic() >= deadline:
                    event = 'grace expired'
                elif cancelled:
                    event = 'cancel'
                else:
                    event = None
                state, effect = gate_step(state, event)
                if effect == 'forward':
                    gate_group(gate.pid, cancelled)
                    deadline = time.monotonic() + GATE_KILL_GRACE
                elif effect == 'kill':
                    gate_group(gate.pid, signal.SIGKILL)
                    if linux:
                        kill_gate_children(gate)
                elif effect == 'sweep':
                    kill_gate_children(gate)
                if state != 'done':
                    time.sleep(.025)
        return gate.returncode if gate.returncode >= 0 else 128 - gate.returncode


ADMISSION_TRANSITIONS = {
    ('launch', b'waiting'): ('queued', 'admission'),
    ('queued', b'progress'): ('queued', 'show'),
    ('queued', b'acquired'): ('running', 'execution'),
}


def admission_step(state, event):
    return ADMISSION_TRANSITIONS.get((state, event), (state, None))


class GateAdmissionTimeout(subprocess.TimeoutExpired):
    def __str__(self):
        return f'gate never got a slot within {format_timeout(self.timeout)}'


def capture_gate(proc, admission, args, timeout, admission_timeout):
    state, phase = 'launch', 'execution'
    limits = {'admission': admission_timeout, 'execution': timeout}
    failures = {'admission': GateAdmissionTimeout, 'execution': subprocess.TimeoutExpired}
    deadline = time.monotonic() + timeout
    stdout, stderr = bytearray(), bytearray()
    output = {proc.stdout.fileno(): stdout, proc.stderr.fileno(): stderr}
    pending = b''
    with selectors.DefaultSelector() as ready:
        for fd in (*output, admission):
            ready.register(fd, selectors.EVENT_READ)
        # An unwrapped command may leave the inherited admission FD open in a descendant.
        while output.keys() & ready.get_map().keys():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise failures[phase](args, limits[phase], bytes(stdout), bytes(stderr))
            for key, _ in ready.select(remaining):
                chunk = os.read(key.fd, 32768)
                if not chunk:
                    ready.unregister(key.fd)
                elif key.fd in output:
                    output[key.fd].extend(chunk)
                else:
                    *lines, pending = (pending + chunk).split(b'\n')
                    for line in lines:
                        progress = line.startswith(b'progress ')
                        state, effect = admission_step(state, b'progress' if progress else line)
                        if effect == 'show' and progress:
                            print(os.fsdecode(line[len(b'progress '):]), file=sys.stderr, flush=True)
                        elif effect in limits:
                            phase = effect
                            deadline = time.monotonic() + limits[phase]
    proc.wait()
    return bytes(stdout), bytes(stderr)


def run_gate(command, cwd, timeout, locks, *, admission_timeout):
    args = ('sh', '-ec', command)
    read_fd, write_fd = os.pipe()
    supervisor = (sys.executable, '-I', '-S', str(SCRIPTS/'closeout.py'),
                  '_supervise_gate_admission', str(os.getpid()), command, str(write_fd), *map(str, locks))
    proc = cancelled = None

    def cancel(signum, _frame):
        nonlocal cancelled
        if cancelled is None:
            cancelled = signum
            if proc is not None:
                proc.send_signal(signum)

    with os.fdopen(read_fd, 'rb') as admission, os.fdopen(write_fd, 'wb') as sender, gate_signals(cancel):
        with subprocess.Popen(supervisor, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              start_new_session=True, pass_fds=(*locks, write_fd)) as proc:
            sender.close()
            if cancelled:
                proc.send_signal(cancelled)
            timed_out = None
            try:
                stdout, stderr = capture_gate(proc, admission.fileno(), args, timeout, admission_timeout)
            except subprocess.TimeoutExpired as exc:
                timed_out = exc
                proc.terminate()
                stdout, stderr = proc.communicate()
                exc.output += stdout
                exc.stderr += stderr
            except BaseException:
                proc.terminate()
                raise
            if proc.returncode >= 0:
                for fd in locks:
                    os.ftruncate(fd, 0)
            if timed_out and not cancelled:
                raise timed_out
    if cancelled:
        raise SystemExit(128 + cancelled)
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, args, stdout, stderr)
    return stdout, stderr


def step(plan, index, succeeded):
    if not succeeded:
        return 'refused' if index == 0 else 'failed', None
    index += 1
    return (index, plan[index]) if index < len(plan) else ('done', None)


def require(condition, message):
    if not condition:
        raise ValueError(message)


# One project per CLI invocation. Keep the process in the ticket checkout for
# docket, locks and documents. Only Git and GitHub default to the code checkout.
CODE = None


def command_dir(args, cwd):
    return CODE if cwd in (None, '.') and args[0] in ('git', 'gh') else cwd


def rate_limit_wait(stderr, headers, exhausted):
    retry = headers.get('retry-after')
    if retry is not None:
        return f'wait at least {retry} seconds'
    reset = headers.get('x-ratelimit-reset') if exhausted else None
    stated = re.search(r'\brate limit resets? at (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)\b', stderr, re.I)
    try:
        if stated:
            when = datetime.strptime(stated[1].upper(), '%Y-%m-%dT%H:%M:%SZ')
        elif reset is not None:
            when = datetime.fromtimestamp(reset, timezone.utc)
        else:
            when = None
        if when is not None:
            return f'wait until {when:%Y-%m-%d %H:%M:%S} UTC'
    except (ValueError, OverflowError, OSError):
        pass
    return 'wait a few minutes; GitHub did not say when'


def check_gh_rate_limit(error):
    if error.cmd[0] != 'gh':
        return
    stderr = os.fsdecode(error.stderr or b'')
    if not re.search(r'\brate limit(?: already)? exceeded\b|\bexceeded (?:the |a |your )?'
                     r'(?:(?:primary|secondary|API) )?rate limit\b', stderr, re.I):
        return
    response = os.fsdecode(error.stdout or b'') + '\n' + stderr
    headers = {name.lower(): int(value) for name, value in re.findall(
        r'^(retry-after|x-ratelimit-(?:reset|remaining)):[ \t]*([0-9]{1,12})[ \t\r]*$', response, re.I | re.M)}
    exhausted = headers.get('x-ratelimit-remaining') == 0
    if re.search(r'\bsecondary rate limit\b', stderr, re.I):
        limit = 'secondary rate limit'
    elif exhausted or re.search(r'\bprimary rate limit\b', stderr, re.I):
        limit = 'primary rate limit'
    else:
        limit = 'API rate limit'
    api = ' GraphQL' if re.search(r'\bGraphQL:', stderr, re.I) else ''
    wait = rate_limit_wait(stderr, headers, exhausted or limit == 'primary rate limit')
    command = shlex.join([sys.executable, *sys.argv])
    raise ValueError(f'GitHub{api} {limit} exceeded; {wait}. Then rerun: {command}') from error


def pinned(args, cwd):
    """Name the origin's repo on a gh command that does not name one."""
    if args[0] != 'gh' or '--repo' in args:
        return args
    repo = origin_repo(command_dir(args, cwd) or '.')
    if args[1] == 'repo':
        return (*args[:3], repo, *args[3:])
    return (*args, '--repo', repo)


def check_origin(*trees):
    for tree in trees:
        require(origin_repo(tree).lower() == origin_repo(tree, push=True).lower(),
                'origin push target differs from fetch')
    require(len({origin_repo(tree).lower() for tree in trees}) == 1, 'worktree origin differs from its checkout')


def output(*args, cwd=None):
    args = pinned(args, cwd)
    try:
        data = subprocess.check_output(args, cwd=command_dir(args, cwd), stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as error:
        check_gh_rate_limit(error)
        raise
    return os.fsdecode(data).removesuffix('\n')


def git(cwd, *args):
    return output('git', *args, cwd=cwd)


def run(*args, cwd=None):
    args = pinned(args, cwd)
    subprocess.run(args, cwd=command_dir(args, cwd), check=True, capture_output=True)


@contextmanager
def git_phase(a):
    global CODE
    records = a.command == 'records'
    with SYNC['locked_project'](records=records, expected=getattr(a, 'project', None),
                                git_lock_timeout=a.git_lock_timeout) as project:
        a.project = project
        CODE = None if records else project[0]
        yield


def committed_file(commit, path):
    entry = git('.', 'ls-tree', commit, '--', path)
    if not entry:
        return None
    mode, kind, blob = entry.split('\t', 1)[0].split()
    require(mode.startswith('100') and kind == 'blob', f'{path} must be a regular file')
    return SYNC['git']('cat-file', 'blob', blob)


def closeout_config(commit):
    path = '.agents/closeout.toml'
    contents = committed_file(commit, path)
    if contents is None:
        return {}
    try:
        data = house_toml.loads(contents.decode('utf-8'))
    except (ValueError, subprocess.CalledProcessError) as error:
        raise ValueError(f'invalid {path}: {error}') from error
    require(data.keys() <= {'local_records', 'target', 'install'}, f'unknown key in {path}')
    require(isinstance(data.get('local_records', False), bool), f'{path} needs a boolean local_records')
    if 'target' in data or 'install' in data:
        require(all(isinstance(data.get(key), str) and data[key].strip() for key in ('target', 'install')),
                f'{path} needs target and install strings')
    return data


def local_design_pictures():
    """Read Docket's own setting where Docket does: the main checkout's HEAD commit."""
    path, key = 'docket.toml', 'local_design_pictures'
    contents = committed_file('HEAD', path)
    # The Python 3.9 reader rejects some valid TOML, so parse only a file that names the setting.
    if contents is None or key.encode() not in contents:
        return False
    try:
        value = house_toml.loads(contents.decode('utf-8')).get(key, False)
    except ValueError as error:
        raise ValueError(f'cannot read {key} in {path}: {error}') from error
    require(isinstance(value, bool), f'{path} needs a boolean {key}')
    return value


def is_picture(path):
    return Path(path).suffix.lower() in ('.png', '.jpg', '.jpeg', '.gif', '.webp')



def local_gate_base(names):
    require(not any(os.environ.get(key) for key in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')),
            'explicit Git directory, worktree or index override')
    require(SYNC['line']('rev-parse', '--show-toplevel') == str(Path.cwd()) and Path('.git').is_dir(),
            'run at the root of the main checkout')
    require(not Path('.git/MERGE_HEAD').exists(), 'merge in progress')
    if names is None:
        try:
            head = SYNC['line']('symbolic-ref', '-q', 'refs/remotes/origin/HEAD')
        except subprocess.CalledProcessError:
            head = ''
        prefix = 'refs/remotes/origin/'
        require(head.startswith(prefix) and head[len(prefix):] not in ('', 'HEAD'),
                'missing local origin/HEAD; ask the coordinator to sync origin')
        default = work = head[len(prefix):]
    else:
        default, work = names
    SYNC['require_checkout'](default, names)
    return default, work, SYNC['remote_tip'](work)


def checkout_base(a, *, refresh=False):
    project = SYNC['project']() if refresh else a.project
    require(project[0] == a.project[0], 'code_repo changed; retry')
    code, names = project
    # Records belong to the ticket remote, never the linked work branch.
    if code and a.command == 'records':
        names = None
    with SYNC['in_checkout'](CODE):
        if a.command == 'gate':
            return local_gate_base(names)
        return SYNC['checkout_base'](names, linked=bool(code), dry_run=a.command == 'records' and a.list)


def checkout(a):
    if a.ticket is not None:
        require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', a.ticket), 'invalid ticket')
    a.default, a.base, a.target = checkout_base(a)
    a.separate = a.base != a.default
    a.protected = a.target if a.separate else 'HEAD'
    # Records of a linked code repo always stay in the ticket checkout, and so do its pictures.
    linked = CODE is not None
    settings = a.command in ('publish', 'records', 'retire', 'design-images')
    a.local_records = linked or (settings and closeout_config('HEAD').get('local_records', False))
    a.local_pictures = linked or (settings and local_design_pictures())
    if a.command == 'records' and a.local_records:
        require(a.list, 'records are local in this checkout')
        print('records are local in this checkout')
    if a.command in ('publish', 'records') and not a.separate:
        require(git('.', 'rev-parse', 'HEAD') == a.target, 'sync main with origin first')
    if a.command not in ('approved', 'queue', 'hand-over'):
        a.repos = configured_repos()
        a.configured = Path.cwd() in a.repos


def configured_repos():
    config = config_path()
    repos = house_toml.loads(config.read_text()).get('repos', []) if config.exists() else []
    require(isinstance(repos, list), 'invalid docket repos')
    return [Path(repo).expanduser().resolve() for repo in repos]


def safe_path(root, relative):
    path = root / relative
    require(path.resolve() == path and not path.is_symlink(), f'unsafe path: {path}')
    return path


def build(a):
    checkout(a)
    read_build(a)


def read_build(a):
    path = document(a.ticket, 'loop')
    try:
        loop = path.read_text()
    except FileNotFoundError as exc:
        raise ValueError(f'no build recorded for {a.ticket}: nothing to publish or retire') from exc
    fields = loop_record.read(a.ticket, loop)
    a.scope = loop_record.fields(loop).get('Coordinator scope')
    a.coordinator = fields.get('Coordinator')
    if 'Tickets' not in fields and 'Ticket' in fields:
        fields['Tickets'] = fields['Ticket']
    coordinator = fields.get('Author') == 'coordinator'
    prepared_only = False
    if a.command == 'retire':
        stage = None
        if a.abandon:
            stages = loop_record.build_stages(loop)
            require(stages and stages[-1]['to'] == 'end', '--abandon needs an already logged end')
            stage = loop_record.current_stage(stages[:-1])
        if not coordinator and 'Terminal' not in fields and not re.search(r'^- Terminal:', loop, re.M):
            if not a.abandon:
                stage = loop_record.current_stage(loop_record.parse_stage_log(loop))
            prepared_only = stage == 'prepare'
    needs_terminal = not (coordinator or prepared_only)
    required = ('Tickets', 'Build name', 'Worktree', 'Branch')
    if coordinator:
        require('Terminal' not in fields, 'coordinator record cannot have a terminal')
    else:
        required += ('Terminal', 'Report') if needs_terminal else ('Report',)
    for key in required:
        require(fields.get(key, '').strip(), f'missing {key} in loop.md')
    a.tickets = fields['Tickets'].split()
    require(a.tickets[0] == a.ticket, 'wrong ticket in loop.md')
    require(all(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', t) for t in a.tickets), 'invalid ticket in loop.md')
    a.name = fields['Build name']
    a.terminal = fields['Terminal'].split()[0] if needs_terminal else None
    require((a.terminal is None or re.fullmatch(r't[0-9a-z]+', a.terminal)) and re.fullmatch(r'[\w][\w.-]*', a.name),
            'invalid terminal or build name')
    a.tree = Path(fields['Worktree'])
    a.moved_from = loop_record.moved_from(loop) if a.command == 'retire' else ()
    require(a.tree.is_absolute() and a.tree.resolve() == a.tree and a.tree != Path.cwd(),
            'invalid build worktree, not the default checkout')
    a.branch = fields['Branch']
    a.base_sha = fields.get('Base SHA')
    a.design = fields['Design']
    a.mockups = a.design == [LAUNCH['DESIGN_ROUND']]
    a.retiring_tip = fields.get('Retiring design tip')
    if a.command == 'publish':
        require(LAUNCH['DESIGN_ROUND'] not in a.design,
                'a design round never publishes; file the design question with its images')
    a.brief = fields.get('Brief')
    require(a.branch not in ('main', 'master', a.default, a.base), 'never operate on a default branch or work branch')
    # A leading + would turn the push into a force push.
    require(not a.branch.startswith(('-', '+', 'refs/')), 'invalid branch')
    require('pr-assets' not in (a.default, a.base, a.branch), 'pr-assets must be a separate evidence branch')
    git('.', 'check-ref-format', 'refs/heads/' + a.branch)
    a.pr = document(a.ticket, 'pr').relative_to(Path.cwd())
    if not coordinator or a.mockups:
        report = Path(fields['Report'])
        require(report.parent == path.parent and report.resolve() == report
                and re.fullmatch(r'report(?:-r(?:[2-9]|[1-9][0-9]+))?\.md', report.name),
                'unexpected report path')
        a.report = report.relative_to(Path.cwd())


def clean(a):
    return clean_tree(a.tree, a.branch)


def check_worktree(tree, branch):
    require((tree/'.git').is_file() and git(tree, 'rev-parse', '--show-toplevel') == str(tree)
            and Path(git(tree, 'rev-parse', '--path-format=absolute', '--git-common-dir')) == (CODE or Path.cwd())/'.git'
            and git(tree, 'branch', '--show-current') == branch, 'wrong worktree or branch')
    require(not Path(git(tree, 'rev-parse', '--absolute-git-dir'), 'MERGE_HEAD').exists(),
            'merge in progress')
    # Git status can hide local edits that worktree remove would discard.
    entries = git(tree, 'ls-files', '-vz').split('\0')
    require(all(not item or item.startswith('H ') for item in entries),
            'cannot verify worktree with hidden or unmerged index entries')


def clean_tree(tree, branch):
    check_worktree(tree, branch)
    return clean_runtime_dirs(tree)


def publication_design(a):
    if not a.design and a.brief:
        brief = Path(a.brief)
        require(brief.parent == Path.cwd()/a.pr.parent and brief.resolve() == brief
                and re.fullmatch(r'brief(?:-r[0-9]+)?\.md', brief.name), 'unexpected brief path')
        text = brief.read_text()
        if re.search(r'^## Design$', text, re.M):
            a.design = LAUNCH['brief_design'](text)
    if not a.design:
        print('warning: no Design line in legacy build; check screenshots manually', file=sys.stderr)
        return {}
    return LAUNCH['check_approval'](a.design, a.tickets)


def template_lines(body):
    # A closing fence must use the same character and at least the opening length.
    fence = None
    for line in body.splitlines():
        if fence:
            if re.fullmatch(r' {0,3}' + fence + fence[0] + r'*[ \t]*', line):
                fence = None
            continue
        opening = re.match(r' {0,3}(`{3,}|~{3,})(.*)', line)
        if opening:
            fence = opening[1]
            require(fence[0] != '`' or '`' not in opening[2], 'invalid opening code fence in pr.md')
            yield ''  # An example cannot join two pieces of a table.
            continue
        require('<!--' not in line and not re.match(r'\s*</?[A-Za-z]', line),
                'use plain Markdown, not HTML or comments, in the marked PR template')
        yield line.rstrip()
    require(not fence, 'close the code fence in pr.md')


def capture_sections(lines):
    # Read only the pr skill's column-zero declarations and contiguous pipe rows.
    sections = {'Summary': [], 'Evidence': []}
    section = None
    rows = []
    table = []
    nested = False
    for line in lines:
        if line.startswith('## '):
            section = line[3:]
        elif re.match(r'^ {0,3}#{1,6}\s|^[#*+ -]*Not verified\b', line, re.I):
            section = None
        # Quotes and lists can continue at column zero until a blank line.
        if not line or line.startswith('## '):
            nested = False
        elif re.match(r'^\s*(?:>|(?:[-*+]|\d+[.)])\s)', line):
            nested = True
        if section == 'Evidence' and not nested and line.startswith('|'):
            require(line.endswith('|') and line.count('|') == 4,
                    'Evidence table needs exactly three cells: | Change | Before | After |')
            cells = [cell.strip() for cell in line[1:-1].split('|')]
            if not table:
                require(cells == ['Change', 'Before', 'After'], 'expected | Change | Before | After | in Evidence')
            elif len(table) == 1:
                require(all(re.fullmatch(r':?-{3,}:?', cell) for cell in cells),
                        'expected | --- | --- | --- | below the Evidence table header')
            table.append(cells)
        else:
            if table:
                require(len(table) >= 3, 'Evidence needs a header, separator and Before/After row')
                rows.extend(table[2:])
                table = []
            if section in sections and not nested:
                sections[section].append(line)
    return sections['Summary'], sections['Evidence'], rows


def capture_file_lines(path):
    data = path.read_bytes()
    if b'\0' in data:
        return
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return
    for number, line in enumerate(text.splitlines(), 1):
        yield path, number, line


def check_owner_names(paths, *, source_lines=()):
    names = [name.strip() for name in os.getenv('DISPATCH_OWNER_NAMES', '').split(',') if name.strip()]
    require(names, 'owner names not configured; set DISPATCH_OWNER_NAMES to a comma-separated list '
            'in your local environment')
    pattern = re.compile(r'(?<!\w)(?:' + '|'.join(map(re.escape, names)) + r')(?!\w)', re.IGNORECASE)
    for path, number, line in chain(chain.from_iterable(map(capture_file_lines, paths)), source_lines):
        require(not pattern.search(line), f'{path}:{number}: owner name found; use a placeholder name')


def added_capture_lines(tree, base, name, path):
    patch = git(tree, '--literal-pathspecs', 'diff', '-U0', '--inter-hunk-context=0', '--no-renames',
                '--no-color', '--no-ext-diff', '--no-textconv', base, '--', name)
    number = None
    for line in patch.split('\n'):
        hunk = re.match(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
        if hunk:
            number = int(hunk[1])
        elif number is not None and line.startswith('+'):
            yield path, number, line[1:]
            number += 1


def capture_source_lines(tree, base):
    changed = set(git(tree, 'diff', '--name-only', '--no-renames', '--diff-filter=AMT', '-z', base, '--').split('\0'))
    untracked = set(git(tree, 'ls-files', '--others', '--exclude-standard', '-z').split('\0'))
    untracked.update(git(tree, 'ls-files', '--others', '-z', '--', '.pi').split('\0'))
    for name in sorted((changed | untracked) - {''}):
        path = safe_path(tree, name)
        if not path.is_file():
            continue
        if name in untracked or '.pi' in Path(name).parts[:-1]:
            yield from capture_file_lines(path)
        else:
            yield from added_capture_lines(tree, base, name, path)


LOCAL_IMAGE = re.compile(r'!\[[^\[\]]*\]\(([^()]*)\)')


def valid_local_picture(src):
    """Repo-relative PNG path beneath the ticket checkout (same rules as docket-core evidence.rs)."""
    return (0 < len(src) <= 4096 and not src.startswith('/') and '\\' not in src and '://' not in src
            and not any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in src)
            and src.lower().endswith('.png') and all(part not in ('', '.', '..') for part in src.split('/')))


def local_picture(src):
    require(valid_local_picture(src), f'refused local picture path: {src}')
    path = Path.cwd()/src
    require(path.resolve() == path and path.is_file() and not path.is_symlink(),
            f'missing or unsafe local picture: {src}')
    return path


def check_local_pictures(body):
    require(not re.search(r'https?://\S*\.png\b|<img\b', body, re.I),
            'this project keeps pictures local: use a repo-relative .png path, not a URL or <img>')
    for src in LOCAL_IMAGE.findall(body):
        local_picture(src)



def prepare_pictures(a):
    folder = Path.cwd()/a.pr.parent/'evidence'
    manifest = folder/'manifest.json'
    a.manifest_changes = set()
    if a.local_pictures:
        # One evidence source per project: these keep pictures in the ticket checkout and upload none.
        require(not os.path.lexists(manifest), 'this project keeps pictures local: remove evidence/manifest.json '
                'and embed repo-relative .png paths in pr.md (sk-w5j)')
        check_local_pictures(a.reviewed_body)
        if not CODE:
            # Every commit counts: a push also uploads pictures that a later commit deletes.
            names = git(a.tree, 'log', '--format=', '--name-only', '--no-renames', '--diff-filter=d',
                        f'{a.target}..HEAD', '--', 'builds')
            committed = sorted({name for line in names.splitlines() if is_picture(name := line.strip('"'))})
            require(not committed, f'rebuild the branch without these committed pictures: {", ".join(committed)}')
        return None
    if not os.path.lexists(manifest):
        return None
    require(manifest.resolve() == manifest and manifest.is_file(), 'unsafe evidence manifest')
    base = git(a.tree, 'merge-base', a.target, a.head)
    check_owner_names([Path.cwd()/getattr(a, 'report', a.pr)], source_lines=capture_source_lines(a.tree, base))
    rows = json.loads(manifest.read_text(), object_pairs_hook=unique_keys)
    require(isinstance(rows, list) and rows, 'expected a list of evidence rows')
    files, changes = {}, a.manifest_changes
    for row in rows:
        require(isinstance(row, dict) and {'change', 'before', 'after'} <= row.keys()
                <= {'change', 'before', 'after', 'extra'} and isinstance(row.get('extra', []), list),
                'expected change, before, after and optional extra list')
        key = row['change']
        require(isinstance(key, str) and re.fullmatch(r'[\w.-]+/[\w-][\w.-]*', key)
                and key.split('/')[0] in a.tickets and key not in changes, f'invalid or duplicate change: {key}')
        changes.add(key)
        sources = [row['after'], *row.get('extra', [])]
        if row['before'] != 'new':
            sources.append(row['before'])
        for source in sources:
            path = Path(source).expanduser()
            if not path.is_absolute():
                require(path.name == source, 'use an evidence filename or an absolute path')
                path = folder/path
            require(path.resolve() == path and path.is_file() and re.fullmatch(r'[\w-][\w.-]*\.png', path.name),
                    f'unsafe or missing picture: {path}')
            dest = f'{key}/{path.name}'
            require(dest not in files, f'duplicate picture: {dest}')
            files[dest] = picture_blob(path)

    pin = picture_commit(a.ticket, files)
    repo = output('gh', 'repo', 'view', '--json', 'nameWithOwner', '--jq', '.nameWithOwner')
    table = ['| Change | Before | After |', '| --- | --- | --- |']
    extras = []

    def image(key, source):
        if source == 'new':
            return 'new'
        return f'![](https://github.com/{repo}/blob/{pin}/{key}/{Path(source).name}?raw=true)'

    for row in rows:
        key = row['change']
        table.append(f"| {key} | {image(key, row['before'])} | {image(key, row['after'])} |")
        for source in row.get('extra', []):
            extras.extend(['', f'{key}: {image(key, source)}'])
    headings = list(re.finditer(r'^## Evidence[ \t]*$', a.reviewed_body, re.M))
    require(len(headings) == 1, 'need one unambiguous Evidence heading')
    pos = headings[0].end()
    a.picture_body = a.reviewed_body[:pos] + '\n\n' + '\n'.join(table + extras) + '\n' + a.reviewed_body[pos:]
    return pin, files


def picture_blob(path):
    data = path.read_bytes()
    require(data.startswith(b'\x89PNG\r\n\x1a\n'), f'not a PNG: {path}')
    return SYNC['git']('-C', CODE or '.', 'hash-object', '-w', '--stdin', data=data).strip()


def check_design_image_label(ticket):
    record = json.loads(output('docket', 'show', ticket, '--json'))
    require(isinstance(record, dict) and record.get('id') == ticket and isinstance(record.get('labels'), list),
            f'cannot verify the design label for {ticket}')
    require('design' in record['labels'], f'{ticket} needs the design label to publish images from a live build')


def check_untracked_design_image(tree, path):
    result = subprocess.run(['git', 'ls-files', '--with-tree=HEAD', '--error-unmatch', '--', path],
                            cwd=tree, capture_output=True)
    require(result.returncode != 0, f'{path} is tracked; keep mockups out of the build branch')
    if result.returncode != 1:
        result.check_returncode()


def check_design_images(a):
    lock_build(a)
    require(not a.local_pictures, 'this project keeps pictures local: put them under builds/<ticket>/evidence '
            'and name each on an Image: line in the report')
    require(a.mockups or a.terminal, 'design-images needs a mockups-only design round or a live build')
    require(a.coordinator and a.coordinator == os.getenv('HC_TERMINAL_ID'), 'run from the recorded coordinator terminal')
    check_worktree(a.tree, a.branch)
    require(a.base_sha and re.fullmatch(r'[0-9a-f]{40}', a.base_sha)
            and git(a.tree, 'merge-base', a.base_sha, 'HEAD') == a.base_sha, 'invalid prototype base SHA')
    report = safe_path(Path.cwd(), a.report)
    require(report.is_file(), f'write the draft design report before publishing: {report}')
    pack = safe_path(Path.cwd(), a.report.parent/'evidence/design-pack.md')
    reports = [report, pack] if pack.is_file() else [report]
    check_owner_names(reports, source_lines=capture_source_lines(a.tree, a.base_sha))

    a.reviewed_pngs = {}
    checked_labels = set()
    for name in a.png:
        match = re.fullmatch(r'([\w.-]+)/[\w-][\w.-]*/[\w-][\w.-]*\.png', name, re.ASCII)
        require(match and match[1] in a.tickets and name not in a.reviewed_pngs,
                f'invalid or duplicate reviewed PNG: {name}')
        relative = Path('.pi/design')/name
        path = safe_path(a.tree, relative)
        if not a.mockups:
            if match[1] not in checked_labels:
                check_design_image_label(match[1])
                checked_labels.add(match[1])
            check_untracked_design_image(a.tree, relative.as_posix())
        require(path.is_file(), f'missing reviewed PNG: {path}')
        a.reviewed_pngs[name] = path


def publish_design_images(a):
    files = {name: picture_blob(path) for name, path in a.reviewed_pngs.items()}
    pin = picture_commit(a.ticket, files)
    repo = output('gh', 'repo', 'view', '--json', 'nameWithOwner', '--jq', '.nameWithOwner')
    push_pictures(a, pin, files)
    for name in files:
        print(f'Image: https://github.com/{repo}/blob/{pin}/{name}?raw=true')


def picture_commit(ticket_id, files):
    # Build an orphan tree (or extend the remote tip) without checking out remote files.
    parent = git('.', 'ls-remote', 'origin', 'refs/heads/pr-assets').split('\t')[0]
    if parent:
        run('git', 'fetch', '--no-tags', '--no-write-fetch-head', 'origin', parent)
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp)/'index'))
        subprocess.run(['git', 'read-tree', parent or '--empty'], cwd=CODE, env=env, check=True, capture_output=True)
        entries = b''.join(b'100644 ' + blob + b'\t' + os.fsencode(name) + b'\0' for name, blob in files.items())
        subprocess.run(['git', 'update-index', '-z', '--index-info'], cwd=CODE, env=env, input=entries, check=True, capture_output=True)
        tree = subprocess.check_output(['git', 'write-tree'], cwd=CODE, env=env, text=True).strip()
    pin = parent
    if not parent or git('.', 'rev-parse', parent + '^{tree}') != tree:
        pin = git('.', 'commit-tree', tree, *(['-p', parent] if parent else []), '-m', f'Evidence for {ticket_id}')
    return pin


def check_captures(a, approvals):
    summary, evidence, rows = capture_sections(a.template)
    tickets = [line[8:].split() for line in summary if line.startswith('Tickets:')]
    require(len(tickets) == 1 and sorted(tickets[0]) == sorted(a.tickets), 'list all build IDs on Tickets: in Summary')
    designs = [line.removeprefix('Design: ') for line in summary if line.startswith('Design:')]
    require(sorted(designs) == sorted(a.design), 'match Design: lines to the brief in Summary')
    changes = set()
    proposals = set()
    for ticket, record in approvals.items():
        if isinstance(record, str):  # Owner quote: the manifest names the changes, not a picked option.
            named = {row[0] for row in rows} if a.local_pictures else a.manifest_changes
            keys = {key for key in named if key.startswith(ticket + '/')}
            require(keys, f'{ticket}: need a Before/After row in '
                    + ('Evidence' if a.local_pictures else 'evidence/manifest.json'))
            changes.update(keys)
            continue
        options = record.get('design_options')
        if not isinstance(options, dict) or not options.get(record['approved_option']):
            LAUNCH['design_error'](f'missing selected changes for {ticket}')
        image_form = None  # One form per question, including unselected options.
        for option in options.values():
            if not isinstance(option, dict):
                LAUNCH['design_error'](f'invalid design_options for {ticket}')
            for name, images in option.items():
                if image_form is None:
                    image_form = type(images)
                if isinstance(images, dict) and 'after' in images and images.keys() <= {'before', 'after'}:
                    urls = images.values()
                elif isinstance(images, list):
                    urls = images
                else:
                    urls = ()
                if (not re.fullmatch(r'[\w-][\w.-]*', name) or type(images) is not image_form
                        or not urls or not all(isinstance(url, str) and url for url in urls)):
                    LAUNCH['design_error'](f'invalid change or images for {ticket}')
                proposals.update(urls)
        changes.update(f'{ticket}/{name}' for name in options[record['approved_option']])
    visual = [re.fullmatch(r'Visual change: (\S+): \S.*', line) for line in summary if line.startswith('Visual change:')]
    require(all(visual) and sorted(m[1] for m in visual) == sorted(changes),
            'need one Visual change: TICKET/NAME: description per selected change in Summary')
    repo = output('gh', 'repo', 'view', '--json', 'nameWithOwner', '--jq', '.nameWithOwner')
    covered = set()
    for key, before, after in rows:
        require(key in changes, f'unapproved change: {key}')
        pattern = rf'https://github.com/{re.escape(repo)}/blob/[0-9a-f]{{40}}/{re.escape(key)}/[\w-][\w.-]*\.png\?raw=true'
        pair = []
        for cell in (before, after):
            if (a.pictures or a.local_pictures) and cell == 'new' and not pair:
                pair.append(cell)
                continue
            image = re.fullmatch(r'!\[[^\[\]]*\]\(([^()\s]+)\)', cell)
            require(image, f'{key}: embed exactly one image in each Before and After cell')
            src = image[1]
            if a.local_pictures:
                require(valid_local_picture(src) and src not in proposals, f'{key}: use new local pictures')
            else:
                require(re.fullmatch(pattern, src) and src not in proposals, f'{key}: use new pr-assets captures')
            pair.append(src)
        require(pair[0] != pair[1], f'{key}: identical Before and After URLs')
        covered.add(key)
    require(covered == changes, f'missing Before/After in Evidence: {sorted(changes - covered)}')
    lines = [line for line in evidence if line.startswith('Captured:')]
    oid = rf'[0-9a-f]{{{len(a.head)}}}'
    pin = re.fullmatch(rf'Captured: ({oid}) ({oid})', lines[0]) if len(lines) == 1 else None
    require(pin, recapture_message(a))
    a.capture_base, a.capture_head = pin.groups()
    require_capture_ancestor(a, a.capture_base, a.target, 'base')
    if is_ancestor(a.tree, a.target, a.head):
        check_capture_head(a)


def recapture_message(a, reason=''):
    detail = f': {reason}' if reason else ''
    return f'recapture the final comparison{detail}; put "Captured: {a.target} {a.head}" in Evidence'


def is_ancestor(tree, ancestor, head):
    if ancestor == head:
        return True
    result = subprocess.run(['git', 'merge-base', '--is-ancestor', ancestor, head],
                            cwd=tree, capture_output=True)
    return result.returncode == 0


def require_capture_ancestor(a, captured, current, kind):
    require(is_ancestor(a.tree, captured, current), recapture_message(
        a, f'captured {kind} {captured[:12]} is not an ancestor of {current[:12]}'))


def capture_neutral(path):
    parts = path.split('/')
    name = parts[-1]
    return (path.startswith(('builds/', 'tickets/', 'docs/specs/')) or name.endswith('.md')
            or fnmatchcase(name, 'test_*.py') or fnmatchcase(name, '*_test.*')
            or any(part in ('test', 'tests') for part in parts[:-1]))


def check_capture_head(a):
    if a.capture_head == a.head:
        return
    require_capture_ancestor(a, a.capture_head, a.head, 'head')
    changed = git(a.tree, 'diff', '--name-only', '--no-renames', '--ignore-submodules=none',
                  '-z', a.capture_head, a.head, '--').split('\0')
    paths = [path for path in changed if path and not capture_neutral(path)]
    if paths:
        names = ', '.join(path if path.isprintable() else repr(path) for path in paths[:10])
        raise ValueError(recapture_message(a, f'{names} changed since {a.capture_head[:12]}'))


def lock_build(a):
    build(a)
    lock_build_tickets(a)


def publish_lock_path(ticket):
    require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket), 'invalid publish ticket')
    return safe_path(Path.cwd(), Path('.git') / f'dispatch-publish-{ticket}.lock')


def lock_build_tickets(a):
    a.gate_locks = []
    for ticket_id in sorted(set(a.tickets)):
        path = publish_lock_path(ticket_id)
        lock = a.locks.enter_context(path.open('a+b'))
        fd = lock.fileno()
        require(os.fstat(fd).st_nlink == 1, f'unsafe path: {path}')
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            pid = os.pread(fd, 32, 0).strip()
            detail = f' (gate supervisor PID {int(pid)})' if pid.isdigit() else ''
            raise ValueError(f'publish already running for {ticket_id}{detail}') from error
        pid = os.pread(fd, 32, 0).strip()
        if pid.isdigit():
            os.ftruncate(fd, 0)
            raise ValueError(f'{ticket_id}: interrupted gate supervisor PID {int(pid)}; inspect before retrying')
        require(not pid, f'{ticket_id}: invalid gate lock contents: {path}')
        a.gate_locks.append(fd)


def publish_identity(a):
    return tuple(a.tickets), a.tree, a.branch


def publish_holds():
    holds = json.loads(output('docket', 'hold', '--list', '--json'))
    require(isinstance(holds, dict), 'invalid docket hold list')
    return holds


def serial_hold_reason(a, after):
    return f'Publish queued behind {after}' if after else f'Publishing in Herdr terminal {a.publish_terminal}'


def owned_serial_hold(a, hold, after):
    return (hold.get('reason'), hold.get('waits_on'), hold.get('by')) == (
        serial_hold_reason(a, after), after or 'rescope', a.publish_terminal)


def replace_serial_holds(a, after, *, replacing=None):
    with ask.checkout_lock():
        instruct.check_stops(a.tickets)
        holds = publish_holds()
        for key in a.tickets:
            require(key not in holds or (replacing and owned_serial_hold(a, holds[key], replacing)),
                    f'{key}: resolve the existing hold before serial publishing')
        # Arm cleanup before writing the first hold, including a partial batch.
        a.locks.callback(clean_serial_holds, a, after)
        for key in a.tickets:
            flags = ('--waits-on', after) if after else ()
            run('docket', 'hold', key, '--reason', serial_hold_reason(a, after), *flags)


def release_serial_holds(a, holds, after):
    for key in a.queued_build[0]:
        if owned_serial_hold(a, holds.get(key, {}), after):
            run('docket', 'release', key)
            del holds[key]


def clean_serial_holds(a, after):
    with ask.checkout_lock():
        release_serial_holds(a, publish_holds(), after)


def serial_publish(a):
    terminal = os.environ.get('HC_TERMINAL_ID', '')
    require(re.fullmatch(r't[0-9a-z]+', terminal), 'serial publish needs a dedicated Herdr terminal')
    current = json.loads(output('hc', 'get', terminal, '--json'))
    labels = current.get('labels', {})
    require(labels.get('publish') == a.ticket and 'ticket' not in labels,
            f'serial publish needs a dedicated Herdr terminal labelled publish={a.ticket} (no ticket label)')
    a.publish_terminal = terminal

    with ExitStack() as predecessor:
        ahead = None
        if a.after is not None:
            path = publish_lock_path(a.after)
            require(path.is_file(), f'{a.after}: no publish lock yet; start the predecessor first')
            ahead = predecessor.enter_context(path.open('rb'))
            require(os.fstat(ahead.fileno()).st_nlink == 1, f'unsafe path: {path}')
        # Admission is serialized; a waiter can only point at an existing
        # reservation and keeps its own until its publish ends.
        with git_phase(a):
            build(a)
            require(a.after not in a.tickets, 'cannot queue a publish behind its own ticket')
            waiting = False
            if ahead is not None:
                try:
                    fcntl.flock(ahead, fcntl.LOCK_SH | fcntl.LOCK_NB)
                except BlockingIOError:
                    waiting = True
            lock_build_tickets(a)
            a.queued_build = publish_identity(a)
        if waiting:
            replace_serial_holds(a, a.after)
            print(f'{a.ticket}: waiting to publish after {a.after}', flush=True)
            fcntl.flock(ahead, fcntl.LOCK_SH)
        replace_serial_holds(a, None, replacing=a.after if waiting else None)


def cancel_serial_publish(signum, _frame):
    raise SystemExit(128 + signum)


def check_gate(a):
    reservation = getattr(a, 'queued_build', None)
    if reservation:
        build(a)
        require(publish_identity(a) == reservation, 'build changed while queued; retry publish')
    else:
        lock_build(a)
    instruct.check_stops(a.tickets)
    require(a.gate and all(g.strip() for g in a.gate), 'provide at least one --gate')
    clean(a)
    a.head = git(a.tree, 'rev-parse', 'HEAD')
    try:
        record = gate_record(a, a.head)
    except ValueError:
        # A stale or invalid receipt is a cache miss, never approval evidence.
        record = None
    a.receipt = record if record and [g['command'] for g in record['gates']] == a.gate else None


def check_publish(a):
    check_gate(a)
    check_origin('.' if CODE is None else CODE, a.tree)
    if (CODE or a.separate) and not branch_name.matches_branch_name(a.branch, a.tickets):
        existing = open_pull(a)
        if not (existing and branch_name.is_pull_recorded(existing['url'])):
            branch_name.check_branch_name(a.branch, a.tickets)
    a.publish_start = a.head
    a.base_moves = 0
    a.deletions = set()
    a.files = [a.report] if a.terminal else []
    a.files.append(a.pr)
    for file in a.files:
        require(safe_path(Path.cwd(), file).is_file(), f'missing {file}')
        if not a.local_records:
            safe_path(a.tree, file)
    a.reviewed_body = a.pr.read_text()
    approvals = publication_design(a)
    a.marked = bool(approvals)
    a.pictures = prepare_pictures(a)
    text = (a.picture_body if a.pictures else a.reviewed_body).rstrip()
    body = list(template_lines(text)) if a.marked else text.splitlines()
    require([line for line in body if line in ('## Summary', '## Evidence', '## Merge Danger')]
            == ['## Summary', '## Evidence', '## Merge Danger'] and body[-1] == FOOTER,
            'pr.md needs Summary, Evidence, Merge Danger and final attribution')
    a.pending = Path(git(a.tree, 'rev-parse', '--absolute-git-dir')) / 'closeout-body-pending'
    if a.marked:
        # Commit the template; only the posted body names the resulting head.
        a.template = body
        check_captures(a, approvals)
    if a.terminal:
        with document(a.ticket, 'loop').open('r+') as record:
            fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(os.fstat(record.fileno()).st_nlink == 1, 'unsafe loop.md')
            text = record.read()
            report = Path.cwd() / a.report
            require(loop_record.current_report(text) == str(report),
                    'report changed during publish')
            if not loop_record.reviewed(text, report):
                if not text.endswith('\n'):
                    record.write('\n')
                stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                LAUNCH['note'](record, 'Reviewed', f'{loop_record.home_relative(report)} at {stamp}')


def merge_subject(ticket, source, destination, *, trial=False):
    action = 'trial merge' if trial else 'merge'
    return f'chore({ticket}): {action} {source} into {destination}'


def merge(a):
    subject = merge_subject(a.ticket, a.base, a.branch)
    # Invalidate before attempting the merge, including on interruption.
    safe_path(Path.cwd(), a.pr.parent/'gates.json').unlink(missing_ok=True)
    run('git', 'merge', '--no-ff', '-m', subject, a.target, cwd=a.tree)
    clean(a)
    a.merged = git(a.tree, 'rev-parse', 'HEAD')
    if a.receipt and a.merged != a.head:
        tested = a.receipt.get('tested', a.receipt['tip'])
        if commit_tree(a.tree, a.merged) != commit_tree(a.tree, tested):
            a.receipt = None
        else:
            a.receipt = dict(a.receipt, documents=[])
    if a.receipt:
        # A retry after a rejected documents commit starts at the clean merge.
        carry_pass(a, a.merged)


class BaseMoved(ValueError):
    """The base moved after publish's gates; execute retries merge, gates and push."""


BASE_MOVED = 'base moved; sync and recapture'


def publish_base_refusal(a, reason, *, detail=''):
    rerun = shlex.join([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]])
    message = f'{BASE_MOVED} ({reason}; base moves absorbed: {a.base_moves})\nRerun: {rerun}'
    return ValueError(f'{message}\n{detail}' if detail else message)


def merge_moved_base(a):
    # A fresh gate run is required at the merged head; a reused or carried pass covered the old base.
    a.receipt = None
    subject = merge_subject(a.ticket, a.base, a.branch)
    merging = subprocess.run(['git', 'merge', '--no-ff', '-m', subject, a.next_base], cwd=a.tree, capture_output=True)
    if merging.returncode:
        # Leave the tree, and its gate pass, where the gates left them: the coordinator syncs and reruns.
        if Path(git(a.tree, 'rev-parse', '--path-format=absolute', '--git-path', 'MERGE_HEAD')).exists():
            run('git', 'merge', '--abort', cwd=a.tree)
        require(git(a.tree, 'rev-parse', 'HEAD') == a.head, 'commit changed during merge')
        detail = os.fsdecode(merging.stdout + merging.stderr).strip()
        raise publish_base_refusal(a, 'could not merge the new base', detail=detail)
    clean(a)
    a.head = git(a.tree, 'rev-parse', 'HEAD')
    a.target = a.next_base
    a.base_moves += 1


def check_copied_documents(a):
    # --all includes unrelated tracked documents and exits 2 on validation errors.
    try:
        check = subprocess.run(['docket', 'check', '--all', '--json'], cwd=a.tree,
                               capture_output=True, timeout=30)
        report = json.loads(check.stdout)
        errors = report['errors']
        require(check.returncode in (0, 2) and isinstance(report['valid'], bool)
                and isinstance(errors, list) and report['valid'] == (not errors)
                and all(isinstance(error[key], str) for error in errors for key in ('file', 'reason', 'command')),
                'unexpected docket check report')
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError):
        print('warning: skipping document pre-check; no usable docket check --all --json report; '
              'deferring to commit hook', file=sys.stderr)
        return
    copied = {str(path) for path in a.files}
    failures = []
    for error in errors:
        if error['file'] not in copied:
            continue
        message = '{file}: {reason}; {command}'.format(**error)
        path = Path(error['file'])
        if error['reason'] == 'not a document layout path' and len(path.parts) >= 3 and path.parts[0] == 'builds':
            if len(path.parts) == 3 and path.name == 'design-pack.md':
                message += f' (move it under {path.parent / "evidence"}/)'
            message += ' (for abandoned attempts, see skills/dispatch/recovery.md → Abandoned attempt records)'
        failures.append(message)
    if failures:
        raise ValueError('\n'.join(failures))


def commit_files(a, subject, rollback=None):
    for file in a.files:
        src = safe_path(Path.cwd(), file)
        dest = safe_path(a.tree, file)
        if file in a.deletions:
            dest.unlink()
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if rollback is not None:
                if dest.exists():
                    rollback.callback(dest.write_bytes, dest.read_bytes())
                else:
                    rollback.callback(dest.unlink, missing_ok=True)
            dest.write_bytes(SYNC['scrub'](src.read_bytes()))
            if a.command == 'records':
                shutil.copymode(src, dest)
    if rollback is not None:
        check_copied_documents(a)
    if a.files:
        run('git', '--literal-pathspecs', 'add', '--', *a.files, cwd=a.tree)
        if rollback is not None:
            rollback.callback(run, 'git', '--literal-pathspecs', 'restore', '--staged', '--', *a.files, cwd=a.tree)
    if git(a.tree, 'diff', '--cached', '--name-only', '-z'):
        run('git', 'commit', '-m', subject, cwd=a.tree)
    if rollback is not None:
        rollback.pop_all()
    a.head = git(a.tree, 'rev-parse', 'HEAD')


def lock_closed(stack, timeout=5):
    # checkout_base requires the main checkout. Keep this lock separate from
    # ask.checkout_lock so a gate never blocks a stop request.
    common = Path.cwd()/'.git'
    stack.enter_context(ask.repo_lock('dispatch-closed.lock', 'closed tickets', timeout))
    return safe_path(common, 'dispatch-closed')


def write_pending(pending, ids):
    with tempfile.NamedTemporaryFile(dir=pending.parent, mode='w', delete=False) as tmp:
        tmp.writelines(f'{ticket_id}\n' for ticket_id in ids)
    os.replace(tmp.name, pending)


def pending_tickets(a, phase):
    phase.enter_context(ask.git_lock(a.git_lock_timeout))
    with ExitStack() as reservation, ExitStack() as queue:
        try:
            # Only publishers compete for the reservation. Retire can append during gates.
            reservation.enter_context(ask.repo_lock('dispatch-closed-publish.lock', 'closed tickets', 0))
            pending = lock_closed(queue, timeout=0)
        except TimeoutError:
            print('Closed tickets: left for a later publish (another publish holds the list)', flush=True)
            return []
        if not pending.exists():
            return []
        paths = []
        ids = pending.read_text().splitlines()
        for ticket_id in dict.fromkeys(ids):
            require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket_id), 'invalid pending ticket')
            path = Path('tickets') / f'{ticket_id}.md'
            src = safe_path(Path.cwd(), path)
            if not src.is_file():
                continue
            if git('.', 'ls-tree', a.target, '--', path):
                if SYNC['published_copy'](path, src.read_bytes(), SYNC['git']('show', f'{a.target}:{path}')):
                    continue
            paths.append(path)
        carried = [path.stem for path in paths]
        if carried != ids:
            write_pending(pending, carried)
        if carried:
            a.closed_lock = a.locks.enter_context(reservation.pop_all())
            a.closed_ids = carried
        return paths


def carry_specs(a, files, body):
    for name in re.findall(r'(?<![\w./-])docs/specs/[a-zA-Z0-9][\w-]*\.md(?![\w/-]|\.\w)', body):
        spec = Path(name)
        for path in (spec, spec.with_suffix('.design.md')):
            if path in files or not safe_path(Path.cwd(), path).is_file():
                continue
            if not git('.', 'ls-tree', a.target, '--', path):
                print(f'Carrying spec: {path}', flush=True)
                files.add(path)


def carry_ancestors(a, files):
    pending = [path for path in files if path.parent == Path('tickets')]
    seen = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        header, separator, body = path.read_text().partition('\n---')
        if not separator or not header.startswith('---\n'):
            continue
        carry_specs(a, files, body)
        parent = re.search(r'^parent: ([a-zA-Z0-9][\w.-]*)$', header, re.M)
        if not parent or parent[1] == 'null':
            continue
        ancestor = Path('tickets') / f'{parent[1]}.md'
        if not safe_path(Path.cwd(), ancestor).is_file():
            continue
        pending.append(ancestor)
        if ancestor not in files and not git('.', 'ls-tree', a.target, '--', ancestor):
            print(f'Carrying parent ticket: {ancestor.stem}', flush=True)
            files.add(ancestor)


def build_records(a, closed):
    files = set(a.files)
    for ticket_id in a.tickets:
        ticket_path = Path('tickets') / f'{ticket_id}.md'
        if safe_path(Path.cwd(), ticket_path).is_file():
            files.add(ticket_path)
        folder = Path('builds') / ticket_id
        for path in safe_path(Path.cwd(), folder).rglob('*'):
            relative = path.relative_to(Path.cwd())
            if relative == a.pr.parent/'gates.json':
                continue  # The live receipt follows the commit; never commit it into itself.
            if relative == folder/'loop.md':
                # Its stage log runs on past this pull request's Approve (merge, close-out); a push
                # would void that Approve. The loop record rides the records pull request instead.
                continue
            if SYNC['managed'](relative) and (path.is_symlink() or not path.is_dir()):
                require(safe_path(Path.cwd(), relative).is_file(), f'not a record file: {path}')
                files.add(relative)
    if closed:
        print(f'Closed tickets: {len(closed)}')
    for path in closed:
        print(f'Carrying closed ticket: {path.stem}', flush=True)
        files.add(path)
    carry_ancestors(a, files)
    return sorted(files)


def documents(a):
    if a.local_records:
        # Publish the reviewed body without copying ticket records into code.
        a.files = []
        a.head = git(a.tree, 'rev-parse', 'HEAD')
        a.pending.touch()
    else:
        with ExitStack() as phase:
            closed = pending_tickets(a, phase)
            write_documents(a, closed)
    if a.marked:
        check_capture_head(a)


def write_documents(a, closed):
    a.files = build_records(a, closed)
    a.body = a.pr if a.marked else safe_path(a.tree, a.pr)
    # Keep the edit pending across a failed gate, push or gh call, not across
    # successful publishes (a later GitHub-only edit belongs to its author).
    if a.marked or a.pictures or not a.body.exists() or a.body.read_bytes() != SYNC['scrub'](a.pr.read_bytes()):
        a.pending.touch()
    with ExitStack() as rollback:
        commit_files(a, f'docs({a.ticket}): publish change documents', rollback)
    if a.receipt and a.head != a.merged:
        files = set(map(str, a.files))
        changed = tested_diff(a.tree, a.receipt, a.head)
        if (git(a.tree, 'show', '-s', '--format=%P', a.head) != a.merged
                or not set(changed) <= files):
            a.receipt = None
        else:
            a.receipt = dict(a.receipt, documents=changed)


def gate_log(a, command, error, *, head=None):
    folder = safe_path(Path.cwd(), a.pr.parent)
    n = 1
    while True:
        path = folder / f'gate-fail-{n}.log'
        try:
            log = path.open('xb')
            break
        except FileExistsError:
            n += 1
    if isinstance(error, GateAdmissionTimeout):
        status = f'admission timeout: {error}'
    elif isinstance(error, subprocess.TimeoutExpired):
        status = f'timeout after {format_timeout(error.timeout)}'
    elif isinstance(error, subprocess.CalledProcessError):
        status = str(error.returncode)
    else:
        status = f'invalidated: {error}'
    with log:
        log.write(f'time: {datetime.now(timezone.utc).isoformat()}\ntip: {head or a.head}\n'
                  f'exit: {status}\ncommand: {command}\n'.encode())
        log.write(b'\nstdout:\n')
        log.write(getattr(error, 'stdout', None) or b'')
        log.write(b'\nstderr:\n')
        log.write(getattr(error, 'stderr', None) or b'')
    return path


def unittest_failure(line):
    return line.startswith(('FAIL: ', 'ERROR: '))


def cargo_failure(line):
    return line.startswith('test ') and line.endswith(' ... FAILED')


def exunit_failure(line):
    return re.match(r'\s*\d+\) test .+', line)


def save_record(path, record):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', delete=False) as tmp:
        json.dump(record, tmp, indent=2)
        tmp.write('\n')
    os.replace(tmp.name, path)


def commit_tree(cwd, commit):
    return git(cwd, 'rev-parse', '--verify', f'{commit}^{{tree}}')


def tested_diff(cwd, record, head):
    tested = record.get('tested', record['tip'])
    changed = git(cwd, 'diff-tree', '--no-commit-id', '-r', '--name-only', '--no-renames',
                  '--ignore-submodules=none', '-z', f'{tested}^{{commit}}', head, '--')
    return sorted(filter(None, changed.split('\0')))


def carry_pass(a, tip):
    tested = a.receipt.get('tested', a.receipt['tip'])
    record = safe_path(Path.cwd(), a.pr.parent/'gates.json')
    save_record(record, dict(a.receipt, tested=tested, base=a.target, tip=tip))


REVIEW_REQUIRED = 'no review recorded for this head; run review before publishing'


def review_not_required():
    try:
        routing = json.loads(subprocess.check_output(['docket', 'repo', 'review-routing', '--json'],
                                                    stderr=subprocess.PIPE, timeout=10))
    except (OSError, subprocess.SubprocessError, ValueError):
        return False
    return isinstance(routing, dict) and routing.get('needs_review') is False


def reviewed_head(entries, stage):
    for entry in reversed(entries):
        if entry.get('kind') == 'check' and entry.get('check') == 'review':
            return entry.get('head') if entry.get('result') == 'pass' else None
        if entry.get('kind') != 'stage':
            continue
        if entry['to'] == 'review':
            if (stage in ('review', 'try-it') and entry.get('graph') == 'allowed'
                    and entry.get('reason') == 'coordinator started review'):
                match = re.fullmatch(r'branch HEAD ([0-9a-f]{40})', entry.get('evidence', ''))
                return match[1] if match else None
            break
        if entry['to'] in ('build', 'correct', 'end') or entry['from'] == 'start':
            break
    return None


def review_covers_start(a, reviewed):
    if not isinstance(reviewed, str) or not re.fullmatch(r'[0-9a-f]{40}', reviewed):
        return False
    head = a.publish_start
    records = ('tickets/', *(f'builds/{ticket}/' for ticket in a.tickets))
    while head != reviewed:
        parents, subject = git(a.tree, 'show', '-s', '--format=%P%n%s', head).split('\n', 1)
        parents = parents.split()
        if len(parents) == 2 and subject == f'chore({a.ticket}): merge {a.base} into {a.branch}':
            on_base = subprocess.run(['git', 'merge-base', '--is-ancestor', parents[1], a.target],
                                     cwd=a.tree, capture_output=True)
            if on_base.returncode:
                return False
        elif len(parents) == 1 and subject == f'docs({a.ticket}): publish change documents':
            changed = git(a.tree, 'diff-tree', '--no-commit-id', '-r', '--name-only', '--no-renames',
                          '--ignore-submodules=none', '-z', parents[0], head).split('\0')[:-1]
            if not changed or not all(path.startswith(records) for path in changed):
                return False
        else:
            return False
        head = parents[0]
    return True


def publish_skips_review(a):
    entries = loop_record.parse_stage_log(document(a.ticket, 'loop').read_text())
    current = loop_record.current_stage(entries)
    if current is None or review_covers_start(a, reviewed_head(entries, current)):
        return False
    if current in ('build', 'publish') and a.design and not a.marked and review_not_required():
        return True
    raise ValueError(REVIEW_REQUIRED)


def gates(a, *, record_path=None):
    if a.receipt:
        clean(a)
        require(git(a.tree, 'rev-parse', 'HEAD') == a.head, 'commit changed before reuse')
        if a.command == 'publish':
            tested = a.receipt.get('tested', a.receipt['tip'])
            if tested != a.head and a.receipt['tip'] != a.head:
                gate_check(a, a.head, 'pass', a.pr.parent/'gates.json', tested=tested)
            carry_pass(a, a.head)
    else:
        record = record_path if record_path is not None else safe_path(Path.cwd(), a.pr.parent/'gates.json')
        record.unlink(missing_ok=True)  # A failed rerun must not leave a green receipt.
        results = run_gates(a, a.tree, a.branch, a.head)
        base_source = 'local_tracking_ref' if a.command == 'gate' else 'origin'
        save_record(record, dict(base=a.target, base_source=base_source, tip=a.head, gates=results))
    if a.command != 'publish':
        return
    if a.base_moves:
        if a.skipped_review:
            require(review_not_required(), REVIEW_REQUIRED)
        return  # The initial gates already logged publish.
    a.skipped_review = publish_skips_review(a)
    LAUNCH['factory_step'](a.ticket, 'publish visible' if a.marked else 'publish',
                           reason=('gates pass; publishing' if a.skipped_review
                                   else 'review passed and the gates pass; publishing'),
                           evidence=f'head {a.head}', head=a.head, review=('pass', a.pr),
                           skip_review=a.skipped_review)


class GateFailure(ValueError):
    def __init__(self, path, error, summary):
        super().__init__(f'{error}\nlog: {path}\n{summary}')
        self.path = path


def gate_check(a, head, result, evidence, *, tested=None):
    if LAUNCH['logged_stage'](a.ticket)[0] is not None:
        loop_record.record_check(a.ticket, 'gate', head=head, result=result, evidence=str(evidence),
                                 foreman=os.environ.get('HC_TERMINAL_ID', ''), tested=tested)


def run_gates(a, tree, branch, commit, *, commands=None):
    loop_record.check_head(commit)
    require(git(tree, 'rev-parse', '--verify', 'HEAD^{commit}') == commit, 'commit changed before gates')
    results = []
    timeout = getattr(a, 'gate_timeout', DEFAULT_GATE_TIMEOUT)
    admission_timeout = getattr(a, 'admission_timeout', DEFAULT_ADMISSION_TIMEOUT)
    for command in (a.gate if commands is None else commands):
        try:
            stdout, stderr = run_gate(command, tree, timeout, getattr(a, 'gate_locks', ()), admission_timeout=admission_timeout)
            clean_tree(tree, branch)
            require(git(tree, 'rev-parse', 'HEAD') == commit, 'commit changed during gates')
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, ValueError) as error:
            path = gate_log(a, command, error, head=commit)
            lines = (os.fsdecode(getattr(error, 'stdout', None) or b'').splitlines()
                     + os.fsdecode(getattr(error, 'stderr', None) or b'').splitlines())
            failures = [line for line in lines
                        if unittest_failure(line) or cargo_failure(line) or exunit_failure(line)]
            summary = '\n'.join(failures or lines[-20:])
            if commands is None:  # Queue probes do not produce a gate receipt.
                gate_check(a, commit, 'fail', path.relative_to(Path.cwd()))
            raise GateFailure(path, error, summary) from error
        timing = [os.fsdecode(line) for stream in (stdout, stderr) for line in stream.splitlines()
                  if line.startswith(b'gate: ')]
        results.append(dict(command=command, exit=0, time=datetime.now(timezone.utc).isoformat(), timing=timing))
    if commands is None:
        gate_check(a, commit, 'pass', a.pr.parent/'gates.json')
    return results


def posted_body(a):
    """The body sent to GitHub: docket requires Captured to name the pull request's head.

    documents() checked that only capture-neutral paths differ from the recorded head.
    """
    body = SYNC['scrub']((a.picture_body if a.pictures else a.reviewed_body).encode()).decode()
    if not a.marked:
        return body
    return body.replace(f'Captured: {a.capture_base} {a.capture_head}',
                        f'Captured: {a.target} {a.head}')


def check_posted_body(a):
    """Ask docket for the verdict its Pull requests screen will give this body."""
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.md') as body:
        body.write(posted_body(a))
        body.flush()
        result = subprocess.run(['docket', 'pull', 'check-body', body.name, a.target, a.head,
                                 *a.tickets, '--json'], capture_output=True, text=True)
    if result.returncode == 2 and result.stderr.startswith("error: unknown command 'check-body'"):
        return  # A docket from before the command: the checks above are all there is.
    try:
        reply = json.loads(result.stdout)
    except json.JSONDecodeError:
        reply = None
    gaps = reply.get('gaps') if isinstance(reply, dict) else None
    if isinstance(gaps, list) and gaps and all(isinstance(gap, dict) for gap in gaps):
        found = '; '.join(': '.join(str(gap.get(key, '')) for key in ('subject', 'item', 'reason')
                                    if gap.get(key)) for gap in gaps)
    else:
        found = result.stderr.strip() or f'exit {result.returncode}, no verdict'
    require(result.returncode == 0 and isinstance(reply, dict) and reply.get('version') == 1
            and reply.get('complete') is True and gaps == [],
            f'docket pull check-body: {found}')


def submit(a, *args, cwd=None):
    if a.command == 'records':
        return output(*args, cwd=cwd)
    args = pinned(args, cwd)
    # Serialize only submission. A gate, network wait or installer must not
    # prevent chat from saving a stop against the next operation.
    with ask.checkout_lock():
        instruct.check_stops(a.tickets)
        child = subprocess.Popen(args, cwd=command_dir(args, cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    with child:
        stdout, stderr = child.communicate()
        if child.returncode:
            error = subprocess.CalledProcessError(child.returncode, args, stdout, stderr)
            check_gh_rate_limit(error)
            raise error
        return os.fsdecode(stdout).removesuffix('\n')


def push_pictures(a, pin, files):
    check_origin('.')
    submit(a, 'git', 'push', 'origin', f'{pin}:refs/heads/pr-assets')
    tip = assets_tip()
    for image in files:
        verify_picture(pin, tip, image)


def push(a):
    clean(a)
    require(git(a.tree, 'rev-parse', 'HEAD') == a.head, 'commit changed before push')
    check_origin('.' if CODE is None else CODE, a.tree)
    if a.command == 'publish' and not CODE:
        require(closeout_config('HEAD').get('local_records', False) == a.local_records,
                '.agents/closeout.toml records policy changed before push')
        require(local_design_pictures() == a.local_pictures, 'docket.toml picture setting changed before push')
    default, base, target = checkout_base(a, refresh=True)
    if (default, base, target) != (a.default, a.base, a.target):
        if a.command != 'publish':
            raise ValueError(BASE_MOVED)
        if (default, base) != (a.default, a.base):
            raise publish_base_refusal(a, 'base branch changed')
        if a.marked or a.pictures:
            raise publish_base_refusal(a, 'captured evidence needs the current base')
        if a.base_moves >= a.max_base_moves:
            raise publish_base_refusal(a, f'base-move limit reached ({a.max_base_moves})')
        a.next_base = target
        raise BaseMoved(f'base moved to {target}; merging it and rerunning the gates')
    if a.command == 'publish' and a.design:
        approvals = LAUNCH['check_approval'](a.design, a.tickets)
        if approvals:
            require(a.pr.read_text() == a.reviewed_body, 'pr.md changed; review again')
            check_captures(a, approvals)
            check_posted_body(a)
    if a.command == 'publish' and a.pictures:
        push_pictures(a, *a.pictures)
    submit(a, 'git', 'push', '-u', 'origin', f'{a.branch}:{a.branch}', cwd=a.tree)
    if hasattr(a, 'closed_ids'):
        with ExitStack() as queue:
            pending = lock_closed(queue)
            ids = pending.read_text().splitlines()
            count = len(a.closed_ids)
            require(ids[:count] == a.closed_ids, 'reserved closed tickets changed during publish')
            write_pending(pending, ids[count:])
        a.closed_lock.close()


def pull_request(a):
    if a.command == 'publish' and (a.local_records or a.marked or a.pictures):
        # gh must post the bytes we checked even if the working copy changes during push.
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8') as snapshot:
            snapshot.write(posted_body(a))
            snapshot.flush()
            a.body = snapshot.name
            return post_pull_request(a)
    return post_pull_request(a)


def open_blockers(target):
    ticket = json.loads(output('docket', 'show', target, '--json'))
    foreign = ticket.get('foreign_blockers', {})
    blockers = []
    for blocker in ticket['blocked_by']:
        row = foreign[blocker] if blocker in foreign else json.loads(output('docket', 'show', blocker, '--json'))
        if row['status'] not in (None, 'closed'):
            blockers.append(blocker)
    return blockers


def open_pull(a):
    prs = json.loads(output('gh', 'pr', 'list', '--head', a.branch, '--state', 'open',
                            '--json', 'url,baseRefName,headRefOid'))
    require(isinstance(prs, list) and len(prs) <= 1, 'ambiguous pull requests')
    if prs:
        require(prs[0]['baseRefName'] == a.base, 'existing PR targets a different base')
        return prs[0]
    return None


def wait_for_head(a, pull, *, sleep=time.sleep, monotonic=time.monotonic):
    """Wait until GitHub shows the pushed head, so the approval and hold name the right commit."""
    deadline = monotonic() + HEAD_WAIT_SECONDS
    while pull and pull.get('headRefOid') not in (None, a.head):
        remaining = deadline - monotonic()
        if remaining <= 0:
            break
        sleep(min(HEAD_POLL_SECONDS, remaining))
        pull = open_pull(a)
    require(pull is None or pull.get('headRefOid') in (None, a.head), 'wrong PR head')
    return pull


def post_pull_request(a):
    pull = wait_for_head(a, open_pull(a))
    if a.command == 'publish' and a.design:
        LAUNCH['check_approval'](a.design, a.tickets)
    if pull:
        url = pull['url']
        if a.command == 'publish' and a.pending.exists():
            submit(a, 'gh', 'pr', 'edit', url, '--body-file', a.body)
    else:
        url = submit(a, 'gh', 'pr', 'create', '--base', a.base, '--head', a.branch,
                     '--title', a.title, '--body-file', a.body)
    if a.command == 'publish':
        a.pending.unlink(missing_ok=True)
    a.url = url
    if a.command == 'publish':
        require(re.fullmatch(r'https://github.com/[\w.-]+/[\w.-]+/pull/[1-9][0-9]*', url), 'invalid pull URL')
        with ask.checkout_lock():
            holds = json.loads(output('docket', 'hold', '--list', '--json'))
            if hasattr(a, 'publish_terminal'):
                release_serial_holds(a, holds, None)
            for target in a.tickets:
                if target in holds:
                    continue
                blockers = open_blockers(target)
                if blockers:
                    print(f'{target}: The pull request is the ask; the ticket waits on {", ".join(blockers)}.')
                else:
                    run('docket', 'hold', target, '--reason', 'Review the pull request', '--waits-on', url)
        LAUNCH['factory_step'](a.ticket, 'published', reason='pull request open for the owner\'s Approve',
                               evidence=f'{url} at {a.head}',
                               pull_pin=dict(pull=url, head=a.head, target=a.base, base=a.target))


def owner_line(a):
    print(a.url)
    if a.configured:
        print(f'Review in docket’s Pull requests screen: {a.url}')
    else:
        print(f'Outside docket config: add this repo to docket, then press Approve on its Pull requests tab. {a.url}')


def terminals(a):
    rows = json.loads(output('hc', 'ls', '--all', '--json'))['terminals']
    require(isinstance(rows, list), 'invalid hc listing')
    by_id = {row['address']: row for row in rows}
    require(len(by_id) == len(rows), 'ambiguous terminal listing')
    parent = by_id.get(a.terminal)
    if parent:
        info = json.loads(output('hc', 'get', a.terminal))
        require(info['address'] == a.terminal and info.get('name') == a.name
                and loop_record.terminal_cwd(info, a.tree, a.moved_from) and info.get('labels', {}).get('ticket') == a.ticket
                and info['labels'].get('role') != 'issue-chat'
                and info['state'] in ('live', 'finished'), f'cannot verify ownership of {a.terminal}')
        parent = info
    earlier = [row for row in rows
               if row['address'] != a.terminal
               and LAUNCH['earlier_attempt'](row, a.name, a.ticket, a.tree, previous_paths=a.moved_from)]
    owners = {row['address'] for row in earlier}
    if a.terminal:
        owners.add(a.terminal)
    children = [row for row in rows if row.get('parent') in owners and row['address'] not in owners]
    if children:
        chats = json.loads(output('hc', 'ls', '--all', '--label', 'role=issue-chat', '--json'))['terminals']
        addresses = {row['address'] for row in chats}
        children = [row for row in children if row['address'] not in addresses]
    require(parent or not any(row.get('parent') == a.terminal for row in children),
            'cannot verify orphaned children')
    for child in children:
        require(child['state'] == 'finished', f'live child {child["address"]}')
    if a.mockups:
        for row in rows:
            if parent and row['address'] == a.terminal:
                row = parent
            cwd = row.get('cwd')
            if row['state'] == 'live' and cwd and Path(cwd).resolve().is_relative_to(a.tree):
                raise ValueError(f'live terminal {row["address"]} in design worktree; finish it before retiring')
    return children + earlier + ([parent] if parent else [])


class LegacyGateReceipt(ValueError):
    """A reused receipt predates recording the publish documents paths."""


def gate_record(a, head):
    retry = 'invalid gates or changed head; review and publish again, then get fresh approval'
    path = safe_path(Path.cwd(), a.pr.parent/'gates.json')
    try:
        record = json.loads(path.read_text(), object_pairs_hook=unique_keys)
    except FileNotFoundError:
        return None
    except (OSError, ValueError, RecursionError) as exc:
        raise ValueError(retry) from exc
    require(isinstance(record, dict) and record.get('tip') == head
            and isinstance(record.get('gates'), list) and record['gates']
            and all(isinstance(g, dict) and type(g.get('exit')) is int and g['exit'] == 0
                    and all(isinstance(g.get(k), str) and g[k].strip() for k in ('command', 'time'))
                    for g in record['gates']), retry)
    if 'tested' in record:
        tested = record['tested']
        require(isinstance(tested, str) and re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', tested), retry)
        if tested != head and 'documents' not in record:
            raise LegacyGateReceipt(f"reused gate receipt is missing documents; run closeout.py regate {a.ticket} "
                                    "--gate '<command>' for every repo and ticket check")
        documents = record.get('documents', [])
        require(isinstance(documents, list) and all(isinstance(p, str) for p in documents), retry)
        try:
            require(set(tested_diff('.', record, head)) <= set(documents), retry)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ValueError(retry) from exc
    return record


def require_gates(a, listed_head):
    record = gate_record(a, listed_head)
    command = f'closeout.py regate {a.ticket}'
    require(record, f"missing gates; run {command} --gate '<command>' for all checks")
    if CODE and a.command == 'approved':
        require(record.get('base') == a.target, 'work branch moved since the gate run; run publish again')
    return [gate['command'] for gate in record['gates']]


def passing(check):
    if 'status' in check:
        return check['status'] == 'COMPLETED' and check.get('conclusion') in ('SUCCESS', 'NEUTRAL', 'SKIPPED')
    return check.get('state') == 'SUCCESS'


# Docket can allow a head by a rule instead of the owner's Approve. Here that never allows a merge.
NOT_OWNER = ('records_only', 'approval_carried', 'type_personal', 'type_prototyping')


def pull_target(url):
    pull = re.fullmatch(r'https://github\.com/([A-Za-z0-9_-]+)/([A-Za-z0-9_.-]+)/pull/([1-9][0-9]*)', url)
    require(pull and pull[2] not in ('.', '..') and int(pull[3]) < 2**64, 'invalid pull request URL')
    target = query('pull', 'checkout', url)
    if target is None:
        # Legacy docket: bind the numbered gh command to a configured origin.
        require(Path.cwd() in configured_repos(), 'need a configured docket ticket repo; watch-only is not supported')
        slug = f'{pull[1]}/{pull[2]}'.lower()
        origin = output('git', 'remote', 'get-url', '--all', 'origin').lower().removesuffix('/').removesuffix('.git')
        require(origin in (f'https://github.com/{slug}', f'git@github.com:{slug}', f'ssh://git@github.com/{slug}'),
                'pull request does not match a single checkout origin')
    else:
        require(target.get('reason') == 'tracked' and target.get('checkout') == str(Path.cwd()),
                'pull request does not match this tracked checkout')
    # GH_REPO or gh's default remote can redirect a bare PR number.
    target_url = output('gh', 'repo', 'view', '--json', 'url', '--jq', '.url')
    require(target_url.lower() == url.rsplit('/pull/', 1)[0].lower(), 'gh target differs from the pull request repo')
    return f'{pull[1]}/{pull[2]}', pull[3]


def report_blockers(record, url, head):
    if not isinstance(record, dict) or record.keys() != {
            'version', 'pull', 'head', 'approved', 'reason', 'approved_at', 'blockers'}:
        return
    blockers = record['blockers']
    if (type(record['version']) is int and record['version'] == 1 and record['pull'] == url
            and record['head'] == head and record['approved'] is False and record['reason'] == 'blocked'
            and record['approved_at'] is None and isinstance(blockers, list) and blockers
            and all(isinstance(b, str) and re.fullmatch(r'[\w][\w.-]*', b) for b in blockers)):
        raise ValueError(f'{url}: blocked by {", ".join(blockers)}')


def require_approval(a, url, *, listed_head=None):
    """Return the pinned command and the owner's approval time, or (None, None) for a pull queue skips."""
    repo, number = pull_target(url)
    view = json.loads(output('gh', 'pr', 'view', number, '--repo', repo, '--json',
                             'state,baseRefName,baseRefOid,headRefName,headRefOid,statusCheckRollup'))
    require(view['state'] == 'OPEN' and view['baseRefName'] == a.base, 'need an open PR into ' + a.base)
    if a.pull is None:
        require(view['headRefName'] == a.branch, 'wrong PR branch')
        require(listed_head == view['headRefOid'], 'head changed; review and publish again')
        if a.command != 'queue':
            require_gates(a, listed_head)
    checks = view.get('statusCheckRollup')
    checks_pass = isinstance(checks, list) and all(isinstance(c, dict) and passing(c) for c in checks)
    if a.command != 'queue':
        require(checks_pass, 'PR checks missing, pending or failed')
    need = f"{url}: owner must press Approve on docket's Pull requests tab for the current head"
    lookup_error = None
    try:
        try:
            raw = subprocess.check_output(['docket', 'pull', 'show', url, '--json'], stderr=subprocess.PIPE, timeout=10)
        except subprocess.CalledProcessError as exc:
            raw, lookup_error = exc.stdout or b'', exc
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError) as exc:
        raise ValueError(f'approval lookup failed; {need}') from exc
    report_blockers(record, url, view['headRefOid'])
    if lookup_error is not None:
        raise ValueError(f'approval lookup failed; {need}') from lookup_error
    if (a.command == 'queue' and isinstance(record, dict) and record.get('approved') is False
            and record.get('reason') in ('missing', 'stale') and record.get('pull') == url):
        return None, None
    if isinstance(record, dict) and record.get('reason') in NOT_OWNER:
        if a.command == 'queue':
            print(f'skip {need}')
            return None, None
        raise ValueError(f"{need}; docket's {record['reason']} rule does not allow a merge here")
    required = {'version', 'pull', 'head', 'approved', 'reason'}
    require(isinstance(record, dict) and record.keys() - {'approved_at'} == required
            and type(record['version']) is int and record['version'] == 1 and record['pull'] == url
            and isinstance(record['head'], str) and re.fullmatch('[0-9a-f]{40}', record['head'])
            and record['head'] == view['headRefOid']
            and record['approved'] is True and record['reason'] == 'owner_approved', need)
    at = record.get('approved_at')
    if a.command == 'queue' or at is not None:
        at = merge_queue.parse_approved_at(url, at)
    if a.command == 'queue':
        require(checks_pass, f'{url}: PR checks missing, pending or failed')
    return f"gh pr merge {number} --merge --repo {repo} --match-head-commit {record['head']}", at


def build_pull(a):
    prs = json.loads(output('gh', 'pr', 'list', '--head', a.branch, '--state', 'all',
                            '--json', 'state,url,headRefName,baseRefName,headRefOid,baseRefOid,isCrossRepository'))
    branch = [pr for pr in prs if pr['headRefName'] == a.branch]
    candidates = [pr for pr in branch if pr['state'] == 'OPEN']
    if not candidates:
        candidates = [pr for pr in branch if pr['state'] == 'MERGED']
    require(candidates, f'no pull request open or merged for {a.branch}')
    require(len(candidates) == 1, 'ambiguous pull requests')
    pr = candidates[0]
    require(pr['baseRefName'] == a.base, 'PR targets a different base')
    return pr


def session_scope(*, coordinator=None):
    address = os.environ.get('HC_TERMINAL_ID')
    if not address:
        return None
    labels = LAUNCH['terminal_labels'](address)
    if coordinator:
        require(labels.get('role') == 'coordinator', f'{coordinator} requires a coordinator')
    return LAUNCH['initiative'](address, labels)


def repo_only():
    require(not session_scope(), 'initiative coordinators must run closeout.py hand-over <ticket>')


def approved(a):
    repo_only()
    requested = a.pull
    if requested is not None:
        checkout(a)
        repo, number = pull_target(requested)
        view = json.loads(output('gh', 'pr', 'view', number, '--repo', repo, '--json', 'headRefName'))
        a.ticket = build_ticket_for_branch(view['headRefName'], missing_ok=True)
    if a.ticket is None:
        url = requested
        command, _ = require_approval(a, url)
    else:
        if requested is None:
            build(a)
        else:
            require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', a.ticket), 'invalid ticket in build path')
            read_build(a)
            a.pull = None  # Enforce the recorded build's branch and gate pin in require_approval.
        pr = build_pull(a)
        url = pr['url']
        require(requested is None or requested == url, 'requested pull does not match the recorded build PR')
        merged = pr['state'] == 'MERGED'
        head = pr['headRefOid']
        stage = loop_record.begin_approval(a.ticket, url, head, already_merged=merged)
        if merged:
            print(f'already merged {url}')
            return
        try:
            command, _ = require_approval(a, url, listed_head=head)
        except (ValueError, KeyError, TypeError, IndexError, OSError, subprocess.SubprocessError):
            # A returned refusal only read inputs. A killed process never reaches this cleanup.
            loop_record.finish_approval(a.ticket)
            raise
        LAUNCH['factory_step'](a.ticket, 'approved', reason='owner approved this head', evidence=f'{url} at {head}')
        loop_record.finish_approval(a.ticket, require_receipt=stage == 'merge-approval')
    print(f'approved {url}')
    print(command)


def notify(scope, message):
    # The ticket note survives a lost prompt, conflict, or ended session.
    try:
        peer = LAUNCH['coordinator_peers'](os.environ.get('HC_TERMINAL_ID')).get(scope)
        if peer:
            run('hc', 'send', peer, message)
            return
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        print(f'notification failed: {exc}', file=sys.stderr)
    print('repo coordinator to handle:', message)


def handover_note(url, head):
    return f'[hand-over] {url} {head}'


def hand_over(a):
    scope = session_scope(coordinator='hand-over')
    require(scope, 'hand-over requires an initiative coordinator')
    with git_phase(a):
        build(a)
    require(a.scope == scope, 'build outside coordinator scope')
    pr = build_pull(a)
    require(pr['isCrossRepository'] is False, 'need a same-repo PR')
    require_approval(a, pr['url'], listed_head=pr['headRefOid'])
    note = handover_note(pr['url'], pr['headRefOid'])
    run('docket', 'note', a.ticket, note)
    notify(None, f'{a.ticket} {note}')


def assets_tip():
    tip = git('.', 'ls-remote', '--exit-code', 'origin', 'refs/heads/pr-assets').split('\t')[0]
    run('git', 'fetch', '--no-tags', '--no-write-fetch-head', 'origin', tip)
    return tip


def verify_picture(pin, tip, image):
    run('git', 'merge-base', '--is-ancestor', pin, tip)
    entry = git('.', 'ls-tree', pin, '--', image)
    require(entry.startswith('100644 blob ') and int(git('.', 'cat-file', '-s', f'{pin}:{image}')) > 0,
            f'missing pr-assets image: {image}')


def verify_local_images(a, report):
    covered = set()
    for line in report.splitlines():
        if not line.strip().startswith('Image:'):
            require(not re.search(r'https?://\S+\.png\b', line, re.I), 'this project keeps pictures local, not on GitHub')
            continue
        match = re.fullmatch(r'Image: (builds/([\w.-]+)/\S+)', line)
        require(match and match[2] in a.tickets, f'invalid design image: {line}')
        local_picture(match[1])
        covered.add(match[2])
    require(covered == set(a.tickets), 'report needs Image: lines with builds/TICKET/ paths for every ticket')


def staging_request(text):
    match = re.search(r'^## Staging check[ \t]*$\n?(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not match:
        return None
    body = ' '.join(match[1].split())
    return None if body.lower().rstrip('.') in ('', 'none', 'n/a', 'not needed', 'no') else body


def file_staging_step(a):
    # Close-out never runs a staging check. It files an owner step when the ticket or pr.md asks for one.
    if not CODE:
        return None
    pr = Path.cwd() / a.pr
    text = staging_request(pr.read_text()) if pr.is_file() else None
    body = json.loads(output('docket', 'show', a.ticket, '--json')).get('body') or ''
    text = text or staging_request(body)
    if not text:
        return None
    item = argparse.Namespace(**vars(a))
    item.step = ('Staging check: ' + text)[:120]
    item.copy, item.then, item.sheet = None, None, []
    item.details = step_details(item)
    owner_ask(item, a.ticket)
    return item.step


def is_recorded_pull(url):
    try:
        raw = subprocess.check_output(['docket', 'pull', 'show', url, '--json'],
                                      stderr=subprocess.PIPE, timeout=10)
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError) as exc:
        raise ValueError(f'approval lookup failed for {url}') from exc
    require(isinstance(record, dict) and record.get('version') == 1 and record.get('pull') == url,
            f'invalid docket verdict for {url}')
    return record.get('reason') != 'unrecorded'


def build_for_branch(a, branch):
    matches = []
    for path in sorted(Path('builds').glob('*/loop.md')):
        fields = loop_record.fields(safe_path(Path.cwd(), path).read_text())
        if fields.get('Branch') == branch:
            ticket_id = path.parent.name
            require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket_id), 'invalid ticket')
            matches.append(ticket_id)
    require(len(matches) <= 1, f'ambiguous build for {branch}')
    if not matches:
        return None
    item = argparse.Namespace(**vars(a))
    item.ticket = matches[0]
    item.branch = branch
    item.pr = safe_path(Path.cwd(), Path('builds') / item.ticket / 'pr.md')
    item.report = safe_path(Path.cwd(), Path('builds') / item.ticket / 'report.md')
    return item


def stacked_gate_commands(item):
    if item is None:
        return []
    path = safe_path(Path.cwd(), item.pr.parent / 'gates.json')
    if not path.is_file():
        return []
    try:
        record = json.loads(path.read_text(), object_pairs_hook=unique_keys)
    except (OSError, ValueError) as exc:
        raise ValueError(f'invalid gates.json for {item.ticket}') from exc
    gates = record.get('gates') if isinstance(record, dict) else None
    require(isinstance(gates, list) and all(isinstance(g, dict) and isinstance(g.get('command'), str)
                                              and g['command'].strip() for g in gates),
            f'invalid gates.json for {item.ticket}')
    return [g['command'] for g in gates]


def fresh_rebased_branch(a, branch):
    stem = f'{branch}-rebased'
    number = 1
    while True:
        candidate = stem if number == 1 else f'{stem}-{number}'
        require(candidate not in (a.base, a.default),
                'refusing to push work or default branch')
        local = git(CODE, 'branch', '--list', candidate)
        remote = git(CODE, 'ls-remote', '--heads', 'origin', 'refs/heads/' + candidate)
        if not local and not remote:
            return candidate
        number += 1


def decide_stacked_action(a, pr, lower_head):
    """Decide retarget, replace (cherry-pick), or stop for a stacked pull request."""
    head = pr['headRefOid']
    require(re.fullmatch('[0-9a-f]{40}', str(head)) is not None, 'GitHub returned an invalid head')
    run('git', 'fetch', '--no-tags', '--no-write-fetch-head', 'origin', head, cwd=CODE)
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder).resolve() / 'check'
        try:
            with git_phase(a):
                run('git', 'worktree', 'add', '--detach', tree, head, cwd=CODE)
            try:
                run('git', 'merge', '--no-commit', '--no-ff', a.target, cwd=tree)
                # Nothing to abort when the head already contains the base; the worktree goes either way.
                return dict(action='retarget', head=head)
            except subprocess.CalledProcessError:
                subprocess.run(['git', 'merge', '--abort'], cwd=tree, capture_output=True)
        finally:
            if not tree.is_symlink() and (tree / '.git').is_file():
                with git_phase(a):
                    run('git', 'worktree', 'remove', '--force', tree, cwd=CODE)
    if is_ancestor(CODE, lower_head, head):
        raw_commits = git(CODE, 'rev-list', '--reverse', f'{lower_head}..{head}')
    else:
        raw_commits = git(CODE, 'rev-list', '--reverse', '--cherry-pick', '--right-only',
                          f'{a.target}...{head}')
    commits = [c for c in raw_commits.splitlines() if c.strip()]
    if not commits:
        return dict(action='stop', reason=f'no stacked commits to cherry-pick onto {a.base}')
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder).resolve() / 'cherry'
        try:
            with git_phase(a):
                run('git', 'worktree', 'add', '--detach', tree, a.target, cwd=CODE)
            for commit in commits:
                try:
                    run('git', 'cherry-pick', commit, cwd=tree)
                except subprocess.CalledProcessError:
                    conflicts = [f for f in git(tree, 'diff', '-z', '--name-only', '--diff-filter=U').split('\0') if f]
                    subprocess.run(['git', 'cherry-pick', '--abort'], cwd=tree, capture_output=True)
                    detail = f': {", ".join(conflicts)}' if conflicts else ''
                    return dict(action='stop', reason=f'conflict cherry-picking onto {a.base}{detail}')
            new_head = git(tree, 'rev-parse', 'HEAD')
            return dict(action='replace', head=new_head, commits=commits)
        finally:
            if not tree.is_symlink() and (tree / '.git').is_file():
                with git_phase(a):
                    run('git', 'worktree', 'remove', '--force', tree, cwd=CODE)


def gate_stacked_retarget(item, head, target, commands, *, merged):
    if item is None or not commands:
        return False
    record = safe_path(Path.cwd(), item.pr.parent / 'gates.json')
    record.unlink(missing_ok=True)
    if merged:
        with trial_tree(item, head) as tree:
            run('git', 'merge', '--no-ff', '-m', merge_subject(item.ticket, item.base, item.branch), target, cwd=tree)
            commit = git(tree, 'rev-parse', 'HEAD')
            tree_id = git(tree, 'rev-parse', 'HEAD^{tree}')
            results = run_gates(item, tree, '', commit, commands=commands)
    else:
        with trial_tree(item, head) as tree:
            tree_id = git(tree, 'rev-parse', 'HEAD^{tree}')
            results = run_gates(item, tree, '', head, commands=commands)
    save_record(record, dict(base=target, tip=head, tree=tree_id, gates=results))
    return True


def retarget_stacked(a):
    fields = 'url,number,state,title,body,baseRefName,headRefName,headRefOid,isCrossRepository'
    pulls = json.loads(output('gh', 'pr', 'list', '--state', 'open',
                              '--base', a.branch, '--limit', '1000', '--json', fields),
                       object_pairs_hook=unique_keys)
    require(isinstance(pulls, list) and len(pulls) < 1000, 'incomplete open PR listing')
    lower_head = a.merged_pr['headRefOid']
    for pr in pulls:
        if (pr.get('state') != 'OPEN' or pr.get('baseRefName') != a.branch
                or pr.get('isCrossRepository') is not False):
            continue
        url = pr['url']
        if not is_recorded_pull(url):
            continue
        number = pull_target(url)[1]
        branch = pr['headRefName']
        decision = decide_stacked_action(a, pr, lower_head)
        action = decision['action']
        item = build_for_branch(a, branch)
        commands = stacked_gate_commands(item)
        if action == 'retarget':
            head = decision['head']
            run('gh', 'pr', 'edit', number, '--base', a.base)
            gate_stacked_retarget(item, head, a.target, commands, merged=True)
            print(f'retargeted {url} to {a.base}; approval does not carry over, owner must approve head {head}',
                  flush=True)
        elif action == 'replace':
            new_head = decision['head']
            new_branch = fresh_rebased_branch(a, branch)
            require(new_branch not in (a.base, a.default),
                    'refusing to push work or default branch')
            check_origin(CODE)
            run('git', 'push', 'origin', f'{new_head}:refs/heads/{new_branch}', cwd=CODE)
            title = pr.get('title') or f'Replace {branch}'
            note = (f'Replaces {url} after {a.branch} merged into {a.base}.\n'
                    f'No approval carried over from {url}; owner must approve this head.\n')
            body_text = (pr.get('body') or '').rstrip()
            combined_body = f'{body_text}\n\n{note}' if body_text else note
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8') as body_file:
                body_file.write(combined_body)
                body_file.flush()
                replacement_url = output('gh', 'pr', 'create', '--base', a.base, '--head', new_branch,
                                         '--title', title, '--body-file', body_file.name)
            gate_stacked_retarget(item, new_head, a.target, commands, merged=False)
            run('gh', 'pr', 'close', number, '--comment',
                f'Replaced by {replacement_url} after {a.branch} merged into {a.base}. No approval carried over.')
            print(f'replaced {url} with {replacement_url} ({new_branch}); no approval carried over',
                  flush=True)
        else:
            reason = decision['reason']
            run('gh', 'pr', 'close', number, '--comment',
                f'Cannot retarget onto {a.base} after {a.branch} merged: {reason}')
            raise ValueError(f'stacked PR {url} conflicts with {a.base} and could not be cherry-picked: {reason}')



def verify_images(a):
    report = safe_path(Path.cwd(), a.report).read_text()
    if a.local_pictures:
        return verify_local_images(a, report)
    repo = output('gh', 'repo', 'view', '--json', 'nameWithOwner', '--jq', '.nameWithOwner')
    pattern = (rf'Image: https://github.com/{re.escape(repo)}/blob/([0-9a-f]{{40}})/'
               r'([\w.-]+)/([\w-][\w.-]*/[\w-][\w.-]*\.png)\?raw=true')
    tip = assets_tip()
    covered = set()
    for line in report.splitlines():
        if not line.strip().startswith('Image:'):
            require(not re.search(r'https?://\S+\.png\b', line, re.I), 'put every design image on an Image: URL line')
            continue
        match = re.fullmatch(pattern, line)
        require(match and match[2] in a.tickets, f'invalid design image: {line}')
        pin, ticket_id, path = match.groups()
        verify_picture(pin, tip, f'{ticket_id}/{path}')
        covered.add(ticket_id)
    require(covered == set(a.tickets), 'report needs Image: URL lines for every ticket on pr-assets')


def check_round_history(a):
    require(a.base_sha and git('.', 'merge-base', a.base_sha, a.tip) == a.base_sha,
            'unsafe design round base')
    # Subtract protected history, not the prototype's own tracking ref or its alias.
    history = git('.', 'rev-list', '--parents', a.tip, '--not', a.protected, '--exclude=origin/HEAD',
                  '--exclude=origin/' + a.branch, '--remotes=origin')
    local = {sha: parents for sha, *parents in (line.split() for line in history.splitlines())}
    advice = '--discard-design-branch skips image proof only; push the base branch to origin or ask'
    require(a.base_sha not in local, f'unsafe design round base {a.base_sha}; {advice}')

    # The merge itself can be disposable, but its incoming parents must be protected.
    descendants = set(git('.', 'rev-list', '--ancestry-path', f'{a.base_sha}..{a.tip}').splitlines())
    incoming = {parent for parents in local.values() for parent in parents[1:]}
    unsafe = [sha for sha in local if sha not in descendants or sha in incoming]
    require(not unsafe, f'unprotected design round commits: {", ".join(unsafe[:3])}; {advice}')


def research_reviews(a):
    """Read the current review for each ticket; an old Accept cannot finish a later review."""
    questions = ask.rows(ask.docket('question', 'ls'))
    waiting, accepted = [], []
    for target in ([a.ticket] if a.only_primary else a.tickets):
        current = ask.docket('show', target)
        require('wayfinder:research' in current['labels'], f'{target} is not a research ticket')
        reviews = [q for q in questions if q.get('kind') == 'review' and q.get('ticket') == target]
        latest = max(reviews, key=lambda q: (q['created'], ask.record_id(q)), default=None)
        open_reviews = [q for q in reviews if ask.open_for(q, target, 'status')]
        answer = latest.get('answer') if latest and latest.get('status') == 'answered' else None
        verdict = answer.get('review') if isinstance(answer, dict) else None
        if (not open_reviews and current['status'] == 'closed' and isinstance(verdict, dict)
                and verdict.get('decision') == 'accept'):
            accepted.append(ask.record_id(latest))
        else:
            require(latest is not None and open_reviews == [latest] and current['status'] != 'closed',
                    f'{target} needs exactly one open review question or a verified Accept for --review')
            waiting.append(ask.record_id(latest))
    return waiting, accepted


def check_retire(a):
    build(a)
    require(a.design_round == a.mockups and (not a.discard_design_branch or a.mockups),
            'use --design-round only and always for a design round')
    require(a.mockups or a.review or a.spec_epic or (a.close or a.keep or '').strip(), 'supply a reason')
    if a.review:
        a.ask_ids, a.accepted_reviews = research_reviews(a)
    if a.abandon:
        require(json.loads(output('docket', 'show', a.ticket, '--json')).get('stage') == 'end',
                '--abandon needs docket at end')
    if a.waits_on:
        require(a.waits_on not in ([a.ticket] if a.only_primary else a.tickets), 'cannot wait on itself')
        # Like docket hold, accept an open ticket of any configured repo.
        dependency = None
        for repo in [Path.cwd(), *(r for r in a.repos if r != Path.cwd() and r.is_dir())]:
            try:
                dependency = json.loads(output('docket', 'show', a.waits_on, '--json', cwd=repo))
                break
            except subprocess.CalledProcessError as error:
                missing = error
        if dependency is None:
            raise missing
        require(dependency['status'] != 'closed', f'{a.waits_on} is closed')
    branch_exists = bool(a.base_sha) and bool(git('.', 'branch', '--list', a.branch))
    a.unchanged = branch_exists and git('.', 'rev-parse', 'refs/heads/' + a.branch) == a.base_sha
    if a.review and not a.ask_ids and a.base_sha and not branch_exists and not os.path.lexists(a.tree):
        # An earlier --review may have retired the build while the review was open.
        a.unchanged = True
    a.abandoned_unmerged = False
    if a.mockups:
        require(not a.only_primary and a.branch != 'pr-assets', 'retire the entire prototype branch only')
        for target in a.tickets:
            status = json.loads(output('docket', 'show', target, '--json'))['status']
            if status == 'closed':
                require(a.discard_design_branch, f'{target} is closed; use --discard-design-branch')
            else:
                require(status in ('in_progress', 'open'), f'unexpected status for {target}: {status}')
        a.tip = git('.', 'rev-parse', 'refs/heads/' + a.branch)
        if a.retiring_tip:
            require(a.tip == a.retiring_tip, 'design branch changed since retirement began')
        else:
            require(a.tree.exists(), 'cannot identify prototype branch without its worktree')
        check_round_history(a)
        if not a.discard_design_branch:
            verify_images(a)
            questions = ask.rows(ask.docket('question', 'ls'))
            missing = [ticket for ticket in a.tickets if not any(
                q.get('kind') == 'design' and q.get('ticket') == ticket and q['status'] in ('open', 'answered')
                for q in questions)]
            require(not missing, 'missing open or answered design question; file the pictured questions per to-tickets: '
                    + '; '.join(f'docket question new --ticket {ticket} --kind design' for ticket in missing))
    elif not a.unchanged:
        a.abandoned_unmerged = a.abandon and check_unmerged_abandon(a)
        if not a.abandoned_unmerged:
            a.merged_pr = merged_pull(a)
            a.merged_url = a.merged_pr['url']
    if a.spec_epic:
        require(not a.unchanged and a.tickets == [a.ticket], '--spec-epic needs a merged single-ticket build')
        epic = json.loads(output('docket', 'show', a.ticket, '--json'))
        require(epic.get('type') == 'epic' and epic['status'] != 'closed', '--spec-epic needs an open epic')
        tickets = json.loads(output('docket', 'ls', '--json'))
        require(any(row.get('parent') == a.ticket and row['status'] != 'closed' for row in tickets),
                '--spec-epic needs an unfinished child')
    if os.path.lexists(a.tree):
        clean(a)
    if a.terminal or a.mockups:
        terminals(a)


def check_unmerged_abandon(a):
    limit = 1000
    prs = json.loads(output('gh', 'pr', 'list', '--head', a.branch, '--state', 'all', '--limit', str(limit),
                            '--json', 'state,headRefName'))
    require(isinstance(prs, list) and len(prs) < limit, f'cannot verify pull requests for {a.branch}')
    states = [pr['state'] for pr in prs if pr['headRefName'] == a.branch]
    require('OPEN' not in states, f'OPEN pull request for {a.branch}; close it before abandoning')
    require(all(state in ('CLOSED', 'MERGED') for state in states), f'unknown pull request state for {a.branch}')
    # gh lists newest first; an older merge may be from a previous use of the branch name.
    if states and states[0] == 'MERGED':
        return False

    ref = 'refs/heads/' + a.branch
    a.abandoned_tip = None
    if git('.', 'branch', '--list', a.branch):
        a.abandoned_tip = git('.', 'rev-parse', ref + '^{commit}')
        # Do not count stale tracking refs, tags or GitHub's pull request refs as backups.
        heads = git('.', 'ls-remote', '--heads', 'origin').splitlines()
        revisions = '\n'.join([a.abandoned_tip, *('^' + row.split()[0] for row in heads)])
        result = subprocess.run(['git', '--no-replace-objects', 'rev-list', '--ignore-missing', '--stdin'],
                                cwd=CODE, input=revisions, check=True, text=True, capture_output=True)
        unpublished = result.stdout.splitlines()
        context = '' if states else 'no pull requests found for branch; '
        require(not unpublished, f'{context}commits not on origin: {", ".join(unpublished)}')
    else:
        require(not os.path.lexists(a.tree), 'cannot verify abandoned branch without its local ref')
    return True


def merged_pull(a):
    pr = json.loads(output('gh', 'pr', 'view', a.branch, '--json',
                           'state,url,headRefName,headRefOid,baseRefName,mergeCommit,isCrossRepository'))
    require(pr['state'] == 'MERGED' and pr['headRefName'] == a.branch and pr['baseRefName'] == a.base
            and pr['url'], f'need a MERGED pull request for {a.branch} into {a.base}')
    return pr


def sync_main(a):
    # The main checkout holds the base (work branch or default), so it follows the merge either way.
    run(sys.executable, SCRIPTS/'sync-main.py', Path.cwd())


def local_base_merges(pr, tip, base):
    head = pr.get('headRefOid')
    if not head or git('.', 'merge-base', head, base) != head:
        return []
    trees = {git('.', 'rev-parse', base + '^{tree}')}
    merged = (pr.get('mergeCommit') or {}).get('oid')
    if merged and git('.', 'merge-base', merged, base) == merged:
        trees.add(git('.', 'rev-parse', merged + '^{tree}'))

    # Follow the build's first parents all the way back to the published head.
    accepted = []
    while tip != head:
        tree, *parents = git('.', 'show', '-s', '--no-notes', '--format=%T %P', tip).split()
        if len(parents) < 2 or tree not in trees:
            return []
        if git('.', 'rev-list', '-1', *parents[1:], '--not', base):
            return []
        accepted.append(tip)
        tip = parents[0]
    return accepted


def verify_merged(a):
    # branch -d by itself may only check the feature's upstream, not the base.
    if git('.', 'branch', '--list', a.branch):
        tip = git('.', 'rev-parse', 'refs/heads/' + a.branch)
        base = git('.', 'rev-parse', a.protected)
        if git('.', 'merge-base', tip, base) != tip:
            merges = local_base_merges(a.merged_pr, tip, base)
            require(merges, f'{a.branch} tip not merged into {a.base}')
            a.local_merge_tip = tip
            for commit in merges:
                print(f'accepted local merge {commit}')
        return tip


def report_finished_epics(parents, scope):
    def finished(epic, count):
        print(f'finished_epic {epic}: all {count} children closed')
        if scope:
            print(f'{epic}: do the README pass before closing the epic')

    try:
        report = query('stalled')
        if report is not None and 'finished_epics' in report:
            if not isinstance(report['finished_epics'], list):
                raise ValueError('invalid finished_epics')
            for row in report['finished_epics']:
                if row['id'] in parents:
                    finished(row['id'], row['children'])
            return
        # Legacy docket only checked direct children here.
        tickets = json.loads(output('docket', 'ls', '--json'))
        children = {parent: [] for parent in parents}
        for row in tickets:
            parent = row.get('parent')
            if parent in children:
                children[parent].append(row['status'])
        for parent, statuses in children.items():
            if statuses and all(status == 'closed' for status in statuses):
                finished(parent, len(statuses))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.SubprocessError) as error:
        print(f'could not check finished epics: {error}', file=sys.stderr)


class StepOption(argparse.Action):
    # Notes attach to the preceding action, so separate append lists lose meaning.
    def __call__(self, parser, namespace, values, option_string=None):
        namespace.sheet = [*namespace.sheet, (option_string, values)]


def step_details(a):
    """Validate before sync and match docket's step list shape on retry."""
    def context():
        return dict(notes=[], warnings=[], images=[])

    details = dict(machine=None, report=None, context=context(), actions=[])
    action = None
    for flag, value in [('--step', a.step), ('--copy', a.copy), ('--then', a.then), *a.sheet]:
        if value is None:
            continue
        require(value.strip() and '\n' not in value and '\r' not in value, f'{flag} needs one nonempty line')
        if flag in ('--step', '--action'):
            require(len(value) <= 120, f'{flag} must be at most 120 characters')
        if flag == '--action':
            require(a.copy is None, '--copy cannot be combined with --action')
            action = dict(action=value, run=None, expect=None, context=context())
            details['actions'].append(action)
        elif flag == '--note':
            (action or details)['context']['notes'].append(value)
        elif flag in ('--run', '--expect', '--machine', '--report'):
            target = action if flag in ('--run', '--expect') else details
            require(target is not None, f'{flag} needs a preceding --action')
            require(target[flag[2:]] is None, f'duplicate {flag}')
            target[flag[2:]] = value
    require(all(item['expect'] for item in details['actions']), 'each --action needs --expect')
    ask.require_step_machine(a.copy is not None or any(item['run'] for item in details['actions']),
                             details['machine'])
    return details


def owner_ask(a, target, *, preflight=False):
    if a.step:
        resume = a.then or f'Read the result and close or continue {target}.'
        fields = dict(ticket=target, state='open', instruction=a.step, then=resume, copy=a.copy)
        create = ['step', 'create', a.step, '--ticket', target, '--then', resume]
        if a.copy:
            create.extend(['--copy', a.copy])
        for pair in a.sheet:
            create.extend(pair)
    else:
        kind = 'choice' if a.option else 'confirm'
        fields = dict(ticket=target, status='open', kind=kind, ask=a.question, options=a.option)
        create = ['question', 'new', '--ticket', target, '--kind', kind, '--title', a.question, '--ask', a.question]
        for label in a.option:
            create.extend(['--option', label])
        if a.recommend is not None:
            create.extend(['--recommend', a.recommend])
        for item in a.evidence or [a.ticket]:
            create.extend(['--evidence', item])

    def matches(record):
        if not all(record.get(key) == value for key, value in fields.items()):
            return False
        if a.step:
            return record.get('details') == a.details if 'details' in record else not a.sheet
        # Older retires used the keep reason as the question title.
        return record['title'] in (a.question, a.keep)

    try:
        return ask.file_or_reuse(target, create, matches=matches, preflight=preflight, replace_owner=True)
    except ask.Conflict as exc:
        if not preflight:  # A concurrent ask after updates is a partial retire.
            raise
        print(f'refused: {exc}', file=sys.stderr)
        raise SystemExit(2)


def ticket(a):
    if a.review:
        run('docket', 'check')
        return
    parents = set()
    closed_design_tickets = []
    targets = [a.ticket] if a.only_primary else a.tickets
    if not (a.abandon or a.mockups or a.unchanged):
        LAUNCH['factory_step'](a.ticket, 'merged', reason='merge verified on the base branch',
                               evidence=a.merged_url)
        # Only after verify_merged, before an owner ask checks for competing pulls.
        with ask.checkout_lock():
            for target in targets:
                holds = json.loads(output('docket', 'hold', '--list', '--json'))
                if holds.get(target, {}).get('waits_on') == a.merged_url:
                    run('docket', 'release', target)
    if a.spec_epic:
        run('docket', 'check')
        return
    if a.step or a.question:
        # Check every target before changing any ticket.
        for target in targets:
            owner_ask(a, target, preflight=True)
        a.ask_ids = []
    for target in targets:
        current = json.loads(output('docket', 'show', target, '--json'))
        status = current['status']
        if a.mockups:
            if status == 'closed':
                closed_design_tickets.append(target)
                continue
            if status == 'in_progress':
                run('docket', 'update', target, '--status', 'open')
            if target != a.ticket:
                hold = json.loads(output('docket', 'hold', '--list', '--json')).get(target, {})
                if hold.get('waits_on') == a.ticket and hold.get('reason') == f'Built in the same build as {a.ticket}':
                    run('docket', 'release', target)
        elif a.close:
            if status != 'closed':
                with ExitStack() as stack:
                    pending = lock_closed(stack)
                    with pending.open('a') as stream:
                        run('docket', 'close', target, '--reason', a.close)
                        print(target, file=stream)
                if current.get('parent'):
                    parents.add(current['parent'])
        else:
            if status != 'open':
                run('docket', 'update', target, '--status', 'open')
            if a.waits_on:
                hold = json.loads(output('docket', 'hold', '--list', '--json')).get(target, {})
                if hold.get('reason') != a.keep or hold.get('waits_on') != a.waits_on:
                    run('docket', 'hold', target, '--reason', a.keep, '--waits-on', a.waits_on)
                    LAUNCH['factory_event'](a.ticket, 'hold', cause='owner',
                                            fact=f'{target} waits on {a.waits_on}: {a.keep}',
                                            evidence='closeout.py retire --keep --waits-on')
            elif a.step or a.question:
                _, ask_id = owner_ask(a, target)
                a.ask_ids.append(ask_id)
                print(f'{target}: {ask_id}', flush=True)
                run('docket', 'note', target, a.keep)
    if parents:
        report_finished_epics(parents, a.scope)
    run('docket', 'check')
    if a.close:
        # Closed work keeps its Go mark until cleared; docket check warns until then.
        for target in targets:
            try:
                run('docket', 'check', '--clean-closed', target)
            except (OSError, subprocess.SubprocessError) as error:
                print(f'could not clear the Go mark of {target}: {error}', file=sys.stderr)
    return closed_design_tickets


def build_previews(a):
    run(sys.executable, SCRIPTS/'preview-cleanup.py', a.name)


def try_it_previews(a):
    run(sys.executable, SCRIPTS/'preview-cleanup.py', 'try-it-' + a.ticket)


def remove_issue_chats(a):
    removed = []
    targets = [a.ticket] if a.only_primary else a.tickets
    # Drain launches that checked the ticket before close. Later ones see it closed.
    lock = os.open('.', os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for key in targets:
            rows = json.loads(output('hc', 'ls', '--all', '--label', 'role=issue-chat',
                                     '--label', f'ticket={key}', '--json'))['terminals']
            require(isinstance(rows, list), 'invalid issue chat listing')
            for row in rows:
                address = row['address']
                if row['state'] != 'live' or '/' in address:
                    continue
                require(re.fullmatch(r't[a-zA-Z0-9]+', address), 'invalid issue chat address')
                info = json.loads(output('hc', 'get', address, '--json'))
                labels = info['labels']
                require(info['address'] == address and labels.get('role') == 'issue-chat'
                        and labels.get('ticket') == key, f'cannot verify issue chat {address}')
                cwd = Path(info['cwd'])
                if info['state'] != 'live' or not cwd.is_absolute() or cwd.resolve() != Path.cwd():
                    continue
                run('hc', 'kill', address)
                run('hc', 'rm', address)
                removed.append(address)
    finally:
        os.close(lock)
    return removed


def remove_terminals(a):
    removed = []
    for row in terminals(a):
        address = row['address']
        if address == a.terminal and row['state'] == 'live':
            run('hc', 'kill', address)
        run('hc', 'rm', address)
        removed.append(address)
    remaining = terminals(a)
    if remaining:
        raise ValueError(f'{remaining[0]["address"]} not removed')
    return removed


def remove_scratch(a):
    removed = []
    errors = (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError)
    for ticket_id in ([a.ticket] if a.only_primary else a.tickets):
        try:
            rows = json.loads(output('hc', 'ls', '--all', '--label', f'ticket={ticket_id}',
                                     '--label', 'scratch=1', '--json'))['terminals']
            require(isinstance(rows, list), 'invalid scratch listing')
            addresses = [row['address'] for row in rows]
            require(all(isinstance(addr, str) and addr for addr in addresses), 'invalid scratch address')
        except errors as exc:
            print(f'cannot list scratch terminals for {ticket_id}: {exc}', file=sys.stderr)
            continue
        for address in addresses:
            if address == a.terminal:
                continue
            try:
                info = json.loads(output('hc', 'get', address, '--json'))
                require(info['address'] == address, f'cannot verify ownership of {address}')
                labels = info['labels']
                if labels.get('role') == 'issue-chat' or labels['ticket'] != ticket_id or labels['scratch'] != '1':
                    continue
                if info['state'] != 'finished':
                    print(f"keeping {info['state']} scratch terminal {address}")
                    continue
                run('hc', 'rm', address)
                removed.append(address)
            except errors as exc:
                print(f'skipping scratch terminal {address}: {exc}', file=sys.stderr)
    return removed


def release_self_slot(a):
    # A self build holds its slot until retire. docket may have freed it already; then the release is a no-op.
    loop = document(a.ticket, 'loop')
    if loop.exists() and loop_record.fields(loop.read_text()).get('Author') == 'coordinator':
        LAUNCH['release_slot'](a.ticket)


def remove_tree(a):
    if os.path.lexists(a.tree):
        if getattr(a, 'abandoned_unmerged', False):
            require(git('.', 'rev-parse', 'refs/heads/' + a.branch) == a.abandoned_tip,
                    'branch moved during retire')
        if getattr(a, 'mockups', False):
            terminals(a)
        if a.command == 'retire':
            issue = worktree_sweep.idle_issue(a.tree, worktree_sweep.terminal_snapshot())
            require(not issue, f'keeping {a.tree}: {issue}')
            row = next((row for row in worktree_sweep.worktrees(CODE or Path.cwd()) if row.path == a.tree), None)
            require(row is not None and not row.locked and not row.prunable, 'cannot retire locked or invalid worktree')
        for runtime in clean(a):
            shutil.rmtree(runtime)
        if getattr(a, 'mockups', False) and not a.retiring_tip:
            # A retry after removing the tree must never adopt a different branch tip.
            with document(a.ticket, 'loop').open('a') as loop:
                LAUNCH['note'](loop, 'Retiring design tip', a.tip)
        run('git', 'worktree', 'remove', a.tree)


def remove_branch(a):
    release_self_slot(a)  # Before the branch goes: the loop record is still there.
    if a.mockups:
        archive = archive_design_branch(a)
        if a.discard_design_branch:
            LAUNCH['factory_step'](a.ticket, 'retired design round',
                                   reason='design round retired before entering design',
                                   evidence='retire --design-round --discard-design-branch')
        return archive
    delete_branch(a)
    if a.review and not a.ask_ids:
        LAUNCH['factory_step'](a.ticket, 'research accepted', reason='owner accepted the research results',
                               evidence=', '.join(a.accepted_reviews), head=a.base_sha if a.unchanged else None)
    if not (a.abandon or a.review):
        evidence = 'retire --spec-epic' if a.spec_epic else (
            f'retire --close {a.close}' if a.close else f'retire --keep {a.keep}')
        LAUNCH['factory_step'](a.ticket, 'abandoned' if a.unchanged else 'retired',
                               reason='retired without a pull request' if a.unchanged else 'build retired',
                               evidence=evidence)
    try:
        loop_record.append_scores(document(a.ticket, 'loop'), a.ticket, a.branch)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f'scores not written for {a.ticket}: {exc}', file=sys.stderr)


def archive_design_branch(a):
    ref = 'refs/heads/' + a.branch
    require('branch ' + ref not in git('.', 'worktree', 'list', '--porcelain').splitlines(),
            'branch still checked out')
    require(git('.', 'rev-parse', ref) == a.tip, 'design branch changed since retirement began')
    stem = archive = 'archive/' + a.branch
    number = 1
    while git('.', 'branch', '--list', '--', archive):
        number += 1
        archive = f'{stem}-{number}'
    run('git', 'branch', '-m', '--', a.branch, archive)
    return archive


def delete_branch(a):
    if git('.', 'branch', '--list', a.branch):
        local_tip = getattr(a, 'local_merge_tip', None)
        if a.separate or local_tip or a.abandoned_unmerged:
            # branch -d may check a ref other than the one that protects this tip.
            # Delete only the tip verified above.
            if a.abandoned_unmerged:
                tip = a.abandoned_tip
                require(tip, 'branch reappeared during retire')
            elif local_tip:
                tip = local_tip
            else:
                tip = a.base_sha if a.unchanged else verify_merged(a)
            ref = 'refs/heads/' + a.branch
            require('branch ' + ref not in git('.', 'worktree', 'list', '--porcelain').splitlines(),
                    'branch still checked out')
            # Unlike branch -D, compare-and-delete only the inspected tip.
            run('git', 'update-ref', '--no-deref', '-d', ref, tip)
            return
        if a.unchanged:
            require(git('.', 'rev-parse', 'refs/heads/' + a.branch) == a.base_sha, 'branch moved during retire')
        else:
            verify_merged(a)
        run('git', 'branch', '-d', a.branch)


FOLDERS = {Path(folder).parts[0]: folder for folder in SYNC['FOLDERS']}


def records_branch(a):
    stem = f'chore/{a.ticket}-records'
    pattern = f'refs/heads/{stem}*'
    local = git('.', 'for-each-ref', '--format=%(objectname) %(refname)', pattern)
    remote = git('.', 'ls-remote', '--heads', 'origin', pattern)
    tips = {}
    for line in local.splitlines() + remote.splitlines():
        tip, ref = line.split()
        tips.setdefault(ref, set()).add(tip)

    number = 1
    while True:
        branch = stem if number == 1 else f'{stem}-{number}'
        require(branch not in (a.default, a.base), 'records branch is the default or work branch')
        existing = tips.get('refs/heads/' + branch)
        if not existing:
            return branch
        refusal = f'inspect existing branch {branch}'
        try:
            pr = json.loads(output('gh', 'pr', 'view', branch, '--json',
                                   'state,headRefName,baseRefName,isCrossRepository'))
            require(isinstance(pr, dict) and pr.get('isCrossRepository') is False and pr.get('state') == 'MERGED' and
                    pr.get('headRefName') == branch and pr.get('baseRefName') == a.base, refusal)
            for tip in existing:
                run('git', 'merge-base', '--is-ancestor', tip, a.target)
        except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
            raise ValueError(refusal) from exc
        number += 1


def check_records(a):
    checkout(a)
    names = [name for name in FOLDERS if not a.folder or name in a.folder]
    folders = [FOLDERS[name] for name in names]
    require(not git('.', 'ls-files', '--unmerged', '-z', '--', *folders), 'unmerged records')
    a.files, _ = SYNC['local_records'](a.target, folders=folders)
    if a.local_pictures:
        a.files = [file for file in a.files if not (file.parts[0] == 'builds' and is_picture(file))]
    a.counts = '\n'.join(f'- {folder}: {sum(f.parts[0] == folder for f in a.files)}' for folder in names)
    if not a.list:
        require(a.files, 'nothing to publish')
        a.branch = records_branch(a)
    a.deletions = set()
    for file in a.files:
        src = safe_path(Path.cwd(), file)
        if not src.exists():
            a.deletions.add(file)
        else:
            require(src.is_file(), f'not a record file: {src}')


def records_tree(a):
    a.tree = Path(tempfile.mkdtemp(prefix='closeout-')).resolve()
    run('git', 'worktree', 'add', '-b', a.branch, a.tree, a.target)


def records_commit(a):
    commit_files(a, f'docs({a.ticket}): coordinator records')
    changed = git(a.tree, 'diff', '--no-renames', '--name-only', '-z', a.target, a.head).split('\0')
    require(set(filter(None, changed)) == set(map(str, a.files)), 'unexpected records diff')
    closed = []
    for file in a.files:
        if file.parent == Path('tickets') and file.suffix == '.md' and file not in a.deletions:
            header = (a.tree/file).read_text().split('\n---', 1)[0]
            if 'status: closed' in header.splitlines():
                closed.append(file.stem)
    a.body = Path(git(a.tree, 'rev-parse', '--absolute-git-dir')) / 'records-pr.md'
    a.body.write_text(f'''## Summary

{a.counts}

Closed tickets: {', '.join(closed) or 'none'}.

## Evidence

- **Before:** {len(a.files)} local record changes on `{a.base}`.
- **After:** verified the same paths in `{a.head}`. No runtime changes to try.

## Merge Danger

**Door:** two-way

**Blast Radius:** records

{FOOTER}
''')


def check_install(a):
    build(a)
    instruct.check_stops(a.tickets)
    pr = merged_pull(a)
    sha = pr['mergeCommit']['oid']
    require(pr['isCrossRepository'] is False and isinstance(sha, str) and re.fullmatch('[0-9a-f]{40}', sha),
            'need a same-repo merge commit')
    a.head = git('.', 'rev-parse', 'HEAD')
    require(git('.', 'merge-base', sha, a.head) == sha, 'sync main to the merge commit first')
    declaration = closeout_config(a.head)
    a.install = None
    if 'install' not in declaration:
        return
    a.install = declaration['install']
    a.destination = declaration['target']
    a.result = safe_path(Path.cwd(), a.pr.parent/'install.json')
    run('git', 'merge-base', '--is-ancestor', a.head, 'refs/remotes/origin/' + a.default)
    run('git', 'diff', '--quiet', a.head, '--', '.', *(f':(exclude){d}' for d in FOLDERS.values()))
    require(git('.', 'rev-parse', 'HEAD') == a.head, 'checkout changed before install')


def install(a):
    if a.install is None:
        print('nothing to install')
        return
    result = dict(target=a.destination, commit=a.head, time=datetime.now(timezone.utc).isoformat(), exit=None)
    save_record(a.result, result)  # A crash leaves an uncertain attempt, not a prior success.
    try:
        submit(a, 'sh', '-ec', a.install, cwd=CODE)
    except subprocess.CalledProcessError as error:
        log = gate_log(a, a.install, error)
        save_record(a.result, dict(result, exit=error.returncode, log=log.name))
        raise ValueError(f'{error}\nlog: {log}') from error
    save_record(a.result, dict(result, exit=0))


def check_regate(a):
    lock_build(a)
    pr = build_pull(a)
    require(pr['state'] == 'OPEN' and pr['isCrossRepository'] is False, 'need an open same-repo PR')
    a.head = pr['headRefOid']
    require(re.fullmatch('[0-9a-f]{40}', a.head) and
            git('.', 'rev-parse', 'refs/remotes/origin/' + a.branch) == a.head,
            'PR head differs from origin; review and publish again')
    try:
        record = gate_record(a, a.head)
    except LegacyGateReceipt:
        if not a.gate:
            raise
        record = None
    if not a.gate and record:
        a.gate = [g['command'] for g in record['gates']]
    require(a.gate and all(g.strip() for g in a.gate), 'provide --gate for every repo and ticket check')


@contextmanager
def trial_tree(a, start):
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder).resolve()/'trial'
        try:
            with git_phase(a):
                run('git', 'worktree', 'add', '--detach', tree, start)
            yield tree
        finally:
            # A failing post-checkout hook can leave the worktree registered.
            if not tree.is_symlink() and (tree/'.git').is_file():
                with git_phase(a):
                    run('git', 'worktree', 'remove', '--force', tree)


def tip_merge_view(a):
    repo, number = pull_target(a.url)
    view = json.loads(output('gh', 'pr', 'view', number, '--repo', repo, '--json',
                             'url,state,baseRefName,headRefName,headRefOid,isCrossRepository,'
                             'mergeStateStatus,statusCheckRollup'))
    require(view['url'] == a.url and view['state'] == 'OPEN' and view['isCrossRepository'] is False
            and view['baseRefName'] == a.base, f'need an open same-repo PR into {a.base}')
    return view


def build_ticket_for_branch(branch, *, missing_ok=False):
    tickets = [path.parent.name for path in Path('builds').glob('*/loop.md')
               if loop_record.fields(safe_path(Path.cwd(), path).read_text()).get('Branch') == branch]
    if missing_ok and not tickets:
        return None
    require(len(tickets) == 1, f'need exactly one build loop for {branch}')
    return tickets[0]


def check_tip_merge_need(view):
    state, checks = view.get('mergeStateStatus'), view.get('statusCheckRollup')
    if state == 'DIRTY':
        return
    if isinstance(checks, list) and all(isinstance(c, dict) for c in checks):
        failed = any(c.get('state') in ('FAILURE', 'ERROR') or (
            c.get('status') == 'COMPLETED' and c.get('conclusion') in (
                'FAILURE', 'CANCELLED', 'TIMED_OUT', 'ACTION_REQUIRED', 'STALE', 'STARTUP_FAILURE')) for c in checks)
        if failed and state in ('BEHIND', 'BLOCKED', 'UNSTABLE'):
            return
        if state == 'BEHIND' and not failed and all(passing(c) or c.get('state') in ('PENDING', 'EXPECTED')
                or c.get('status') in ('IN_PROGRESS', 'QUEUED', 'PENDING', 'WAITING', 'REQUESTED') for c in checks):
            raise ValueError('only behind; nothing to do')
    raise ValueError(f'cannot confirm a conflict or failing checks (GitHub merge state: {state})')


def check_tip_merge_head(a, view):
    require(view['headRefName'] == a.branch and view['headRefOid'] == a.head
            and git('.', 'rev-parse', 'refs/remotes/origin/' + a.branch) == a.head,
            'PR head differs from origin or the recorded head; review and publish again')
    clean(a)
    require(git(a.tree, 'rev-parse', 'HEAD') == a.head, 'build head differs from the PR; review and publish again')


def check_tip_merge(a):
    scope = session_scope(coordinator='tip-merge')
    if a.pull is not None:
        checkout(a)
        a.url = a.pull
        view = tip_merge_view(a)
        a.ticket = build_ticket_for_branch(view['headRefName'])
        require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', a.ticket), 'invalid ticket in build path')
        read_build(a)
        lock_build_tickets(a)
        a.head = view['headRefOid']
    else:
        lock_build(a)
        listed = build_pull(a)
        a.url, a.head = listed['url'], listed['headRefOid']
        view = tip_merge_view(a)
    require(a.scope == scope, 'build outside coordinator scope')
    require(not a.mockups, 'a design round never publishes')
    instruct.check_stops(a.tickets)
    require(isinstance(a.head, str) and re.fullmatch('[0-9a-f]{40}', a.head), 'invalid PR head')
    check_tip_merge_need(view)
    check_tip_merge_head(a, view)
    require(git(a.tree, 'merge-base', a.head, a.target) != a.target, 'PR already includes the base tip')
    a.gate = require_gates(a, a.head)


def tip_merge_round(a, detail):
    message = f'Tip merge of {a.base} at {a.target} into {a.url} at {a.head} failed. Nothing was pushed.'
    if not a.terminal:
        raise ValueError(f'{message} No build terminal; fix and publish again.\n{detail}')
    with tempfile.TemporaryDirectory() as folder:
        findings = Path(folder)/'findings.md'
        excerpt = '\n'.join('    ' + line for line in detail.splitlines())
        findings.write_text(f'## This round\n{message}\nFix the failure in the build worktree and report again.\n\n'
                            f'{excerpt}\n', encoding='utf-8')
        try:
            output(sys.executable, str(SCRIPTS/'launch.py'), 'round', a.ticket, '--from', str(findings))
        except subprocess.CalledProcessError as exc:
            error = os.fsdecode((exc.stdout or b'') + (exc.stderr or b'')).strip()
            raise ValueError(f'{message}\n{detail}\nCould not send a fix round: {error}') from exc
    raise ValueError(f'{message} Sent a fix round to {a.ticket}.\n{detail}')


def gate_tip_merge(a):
    instruct.check_stops(a.tickets)
    try:
        with trial_tree(a, a.head) as tree:
            try:
                subject = merge_subject(a.ticket, a.base, a.branch)
                run('git', 'merge', '--no-ff', '-m', subject, a.target, cwd=tree)
            except subprocess.CalledProcessError as exc:
                # Git can leave MERGE_HEAD after commit-msg refuses a clean merge.
                conflicts = git(tree, 'ls-files', '--unmerged')
                if Path(git(tree, 'rev-parse', '--absolute-git-dir'), 'MERGE_HEAD').exists():
                    run('git', 'merge', '--abort', cwd=tree)
                detail = os.fsdecode((exc.stdout or b'') + (exc.stderr or b'')).strip()
                if not conflicts:
                    raise ValueError(f'merge commit refused by a hook; nothing was pushed:\n{detail}') from exc
                raise TipMergeFailure(f'git merge failed:\n{detail}') from exc
            a.merged = git(tree, 'rev-parse', 'HEAD')
            require(git(tree, 'show', '-s', '--format=%P', a.merged) == f'{a.head} {a.target}',
                    'expected exactly one merge commit')
            trial = argparse.Namespace(**vars(a))
            trial.tree, trial.branch, trial.head, trial.receipt = tree, '', a.merged, None
            receipt = tree.parent/'gates.json'
            try:
                clean(trial)
                gates(trial, record_path=receipt)
            except GateFailure as exc:
                raise TipMergeFailure(f'gate failed at {a.merged}; log: {Path.cwd()/exc.path}') from exc
            except ValueError as exc:
                raise TipMergeFailure(f'gate invalidated {a.merged}: {exc}') from exc
            a.merge_receipt = json.loads(receipt.read_text())
    except TipMergeFailure as exc:
        tip_merge_round(a, str(exc))


class TipMergeFailure(ValueError):
    """A merge or gate failure to send back after the trial worktree is removed."""


def push_tip_merge(a):
    check_origin('.' if CODE is None else CODE, a.tree)
    require(checkout_base(a, refresh=True) == (a.default, a.base, a.target), 'base moved; rerun tip-merge')
    view = tip_merge_view(a)
    check_tip_merge_head(a, view)
    check_tip_merge_need(view)
    receipt = safe_path(Path.cwd(), a.pr.parent/'gates.json')
    ref = 'refs/heads/' + a.branch
    require(git(a.tree, 'ls-remote', '--heads', 'origin', ref) == f'{a.head}\t{ref}',
            'origin PR branch moved; inspect it before retrying')
    instruct.check_stops(a.tickets)
    run('git', 'merge', '--ff-only', a.merged, cwd=a.tree)
    clean(a)
    require(git(a.tree, 'rev-parse', 'HEAD') == a.merged, 'gated commit changed before push')
    submit(a, 'git', 'push', '-u', 'origin', f'{a.branch}:{a.branch}', cwd=a.tree)
    save_record(receipt, a.merge_receipt)
    print(f'{a.url} pushed at {a.merged}')


def regate(a):
    path = safe_path(Path.cwd(), a.pr.parent/'gates.json')
    path.unlink(missing_ok=True)  # Even a same-base rerun can fail.
    with trial_tree(a, a.head) as tree:
        subject = merge_subject(a.ticket, a.base, a.branch)
        run('git', 'merge', '--no-ff', '-m', subject, a.target, cwd=tree)
        commit = git(tree, 'rev-parse', 'HEAD')
        tree_id = git(tree, 'rev-parse', 'HEAD^{tree}')
        results = run_gates(a, tree, '', commit)
    save_record(path, dict(base=a.target, tip=a.head, tree=tree_id, gates=results))


def candidates(a):
    # Drive discovery from live PRs, not historical or retired loop records.
    pulls = json.loads(output('gh', 'pr', 'list', '--state', 'open', '--base', a.base, '--limit', '1000',
                              '--json', 'state,url,headRefName,baseRefName,headRefOid,isCrossRepository'))
    require(isinstance(pulls, list) and len(pulls) < 1000, 'incomplete open PR listing')
    branches = {}
    for pr in pulls:
        if pr['state'] == 'OPEN' and pr['baseRefName'] == a.base and pr['isCrossRepository'] is False:
            branch = pr['headRefName']
            require(branch not in branches, f'ambiguous pull requests for {branch}')
            branches[branch] = pr
    seen = set()
    for path in Path('builds').glob('*/loop.md'):
        ticket_id = path.parent.name
        fields = loop_record.fields(safe_path(Path.cwd(), path).read_text())
        branch = fields.get('Branch')
        if branch not in branches:
            continue
        require(branch not in seen, f'ambiguous build for {branch}')
        seen.add(branch)
        require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket_id), 'invalid ticket')
        item = argparse.Namespace(**vars(a))
        item.ticket = ticket_id
        read_build(item)
        pr = branches[branch]
        item.url, item.head = pr['url'], pr['headRefOid']
        event = 'own'
        if item.scope:
            note = handover_note(item.url, item.head)
            body = json.loads(output('docket', 'show', item.ticket, '--json'))['body']
            handed = re.search(r'^- \d{4}-\d\d-\d\d [^:\n]+: ' + re.escape(note) + '$', body, re.M)
            event = 'handed-over' if handed else 'not-handed-over'
        state, effects = merge_queue.step('open', event)
        if 'verify' not in effects:
            continue
        command, item.at = require_approval(item, item.url, listed_head=item.head)
        item.state, effects = merge_queue.step(state, 'approved' if command else 'unapproved')
        if 'order' not in effects:
            continue
        item.gate = require_gates(item, item.head)
        require(git('.', 'rev-parse', 'refs/remotes/origin/' + item.branch) == item.head,
                f'{item.ticket}: PR head differs from origin')
        yield item


def trial_merge(item, base, commands):
    with trial_tree(item, base) as tree:
        short = git(tree, 'rev-parse', '--short', item.head)
        subject = merge_subject(item.ticket, short, item.base, trial=True)
        try:
            run('git', 'merge', '--no-ff', '-m', subject, item.head, cwd=tree)
        except subprocess.CalledProcessError as error:
            path = gate_log(item, f'git merge {item.head} into {base}', error)
            raise GateFailure(path, error, 'trial merge failed') from error
        commit = git(tree, 'rev-parse', 'HEAD')
        combined = list(dict.fromkeys(commands + item.gate))
        run_gates(item, tree, '', commit, commands=combined)
        return commit, combined


def queue(a):
    repo_only()
    with git_phase(a):
        checkout(a)
    items = sorted(candidates(a), key=lambda item: (item.at, item.url))
    base, commands = a.target, []
    results = []
    for item in items:
        pin = f'{item.ticket} {item.url} {item.head}'
        state, effects = merge_queue.step(item.state, 'gate' if a.gate else 'list')
        if 'pin' in effects:
            print(pin)
            continue
        if 'trial' in effects:
            try:
                trial = trial_merge(item, base, commands)
                event = 'pass'
            except GateFailure as error:
                event = 'fail'
                message = f'{pin} breaks; log: {error.path}'
            state, effects = merge_queue.step(state, event)
        if 'advance' in effects:
            base, commands = trial
        if 'command' in effects:
            results.append((item, pin, None))
        if 'note' in effects:
            run('docket', 'note', item.ticket, message)
            results.append((item, pin, message))
        if 'notify' in effects and item.scope:
            notify(item.scope, message)
    if not results:
        return
    # A gate can take minutes. Never emit a command from the earlier snapshot.
    with git_phase(a):
        require(checkout_base(a, refresh=True) == (a.default, a.base, a.target), 'base moved; rerun queue --gate')
    lines = []
    for item, pin, failure in results:
        if failure:
            lines.append(failure)
            continue
        command, at = require_approval(item, item.url, listed_head=item.head)
        require(command and at == item.at,
                f'{pin}: approval changed; rerun queue --gate')
        require(require_gates(item, item.head) == item.gate, f'{pin}: gates changed; rerun queue --gate')
        instruct.check_stops(item.tickets)
        lines.extend((f'{pin} ready to merge', command))
    print(*lines, sep='\n')


# Each plan starts with a read-only guard. Later failures leave work for a retry.
PLANS = {
    'approved': (approved,),
    'hand-over': (hand_over,),
    'queue': (queue,),
    'install': (check_install, install),
    'gate': (check_gate, gates),
    'regate': (check_regate, regate),
    'tip-merge': (check_tip_merge, gate_tip_merge, push_tip_merge),
    'publish': (check_publish, merge, documents, gates, push, pull_request),
    'design-images': (check_design_images, publish_design_images),
    'records': (check_records, records_tree, records_commit, push, pull_request, remove_tree),
    'retire': (check_retire, sync_main, verify_merged, ticket, file_staging_step, retarget_stacked, remove_issue_chats,
               build_previews, try_it_previews,
               remove_terminals, remove_scratch, remove_tree, remove_branch),
}


TARGETS = {
    merge: 'base', merge_moved_base: 'base', sync_main: 'base', verify_merged: 'branch', gates: 'branch', push: 'branch',
    pull_request: 'branch', build_previews: 'name', remove_terminals: 'terminal',
    records_tree: 'tree', records_commit: 'branch', remove_tree: 'tree', remove_branch: 'branch',
}


def target(a, effect):
    if effect in (ticket, remove_issue_chats, remove_scratch) and not a.only_primary:
        return ','.join(a.tickets)
    if effect is try_it_previews:
        return 'try-it-' + a.ticket
    return getattr(a, TARGETS.get(effect, 'ticket'), a.ticket)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    publish = commands.add_parser('publish')
    publish.add_argument('ticket')
    publish.add_argument('--title', required=True)
    serial = publish.add_mutually_exclusive_group()
    serial.add_argument('--serial', action='store_true', help='start a recorded publish chain')
    serial.add_argument('--after', metavar='TICKET', help='record a wait for this publish before starting')
    publish.add_argument('--gate', action='append')
    publish.add_argument('--max-base-moves', type=int, default=DEFAULT_MAX_BASE_MOVES, metavar='N',
                         help='maximum base moves to merge and retest before stopping (default: %(default)s)')
    images = commands.add_parser('design-images', help='check and publish reviewed design-round PNGs')
    images.add_argument('ticket')
    images.add_argument('--png', action='append', required=True, metavar='TICKET/CHANGE/FILE.png')
    gate = commands.add_parser('gate')
    gate.add_argument('ticket')
    gate.add_argument('--gate', action='append', required=True)
    for runner in (gate, publish):
        runner.add_argument('--gate-timeout', default=str(DEFAULT_GATE_TIMEOUT), metavar='SECONDS',
                            help='time per check (default: %(default)s)')
        runner.add_argument('--admission-timeout', default=str(DEFAULT_ADMISSION_TIMEOUT), metavar='SECONDS',
                            help='time per gate waiting for a slot (default: %(default)s)')
    trial = commands.add_parser('regate')
    trial.add_argument('ticket')
    trial.add_argument('--gate', action='append')
    commands.add_parser('install').add_argument('ticket')
    retire = commands.add_parser('retire')
    retire.add_argument('ticket')
    handover = commands.add_parser('hand-over')
    handover.add_argument('ticket')
    handover.set_defaults(pull=None)
    waiting = commands.add_parser('queue')
    waiting.set_defaults(ticket=None, pull=None)
    waiting.add_argument('--gate', action='store_true')
    approval = commands.add_parser('approved').add_mutually_exclusive_group(required=True)
    approval.add_argument('ticket', nargs='?')
    approval.add_argument('--pull', metavar='URL', help='check a pull request without a build loop')
    tip = commands.add_parser('tip-merge', help='gate and push a clean merge of the base into an open build PR')
    tip_target = tip.add_mutually_exclusive_group(required=True)
    tip_target.add_argument('ticket', nargs='?')
    tip_target.add_argument('--pull', metavar='URL', help='select an open PR with a build loop')
    reason = retire.add_mutually_exclusive_group(required=True)
    reason.add_argument('--close')
    reason.add_argument('--spec-epic', action='store_true', help='retire a merged spec build whose ticket became the epic')
    reason.add_argument('--design-round', action='store_true', help='keep tickets open after mockups')
    reason.add_argument('--review', action='store_true', help='retire a research build and finish its log after Accept')
    retire.add_argument('--discard-design-branch', action='store_true', help='archive mockups without question or image proof')
    forms = '--keep requires exactly one of --step, --question, --waits-on or --abandon'
    reason.add_argument('--keep', metavar='REASON', help=forms)
    retire.add_argument('--step', help='what the owner should try and see')
    retire.add_argument('--copy', help='command to copy for --step')
    retire.add_argument('--then', help='how to resume after --step')
    retire.set_defaults(sheet=[])
    for option in ('action', 'run', 'expect', 'machine', 'report', 'note'):
        retire.add_argument('--' + option, action=StepOption, help=f'docket step create --{option}')
    retire.add_argument('--question', help='ask the owner for confirmation or a choice')
    retire.add_argument('--option', action='append', default=[], help='choice for --question (repeatable)')
    retire.add_argument('--recommend', metavar='TEXT', help='suggested answer for --question')
    retire.add_argument('--evidence', metavar='ITEM', action='append',
                        help='source for --question (repeatable; defaults to the primary ticket)')
    retire.add_argument('--waits-on', metavar='TICKET', help='wait for a non-closed ticket')
    retire.add_argument('--abandon', action='store_true', help='retire after a logged end without filing an ask or hold')
    retire.add_argument('--only-primary', action='store_true')
    records = commands.add_parser('records')
    records.add_argument('--ticket')
    records.add_argument('--title')
    records.add_argument('--list', action='store_true', help='show paths and counts without publishing')
    records.add_argument('--folder', action='append', choices=FOLDERS, help='limit to this folder (repeatable)')
    a = parser.parse_args()
    a.git_lock_timeout = ask.GIT_LOCK_TIMEOUT
    if a.command in ('gate', 'publish'):
        for name in ('gate_timeout', 'admission_timeout'):
            try:
                setattr(a, name, positive_seconds(getattr(a, name)))
            except ValueError as exc:
                parser.exit(2, f"refused: --{name.replace('_', '-')} {exc}\n")
        try:
            a.git_lock_timeout = positive_seconds(os.getenv('DISPATCH_GIT_LOCK_TIMEOUT', CLOSEOUT_GIT_LOCK_TIMEOUT))
        except ValueError as exc:
            parser.exit(2, f'refused: DISPATCH_GIT_LOCK_TIMEOUT {exc}\n')
    if a.command == 'publish' and a.max_base_moves < 0:
        publish.error('--max-base-moves must be nonnegative')
    if a.command == 'records' and not a.list and not (a.ticket and a.title):
        records.error('--ticket and --title are required unless listing')
    if a.command == 'retire':
        selected = [v for v in (a.step, a.question, a.waits_on) if v is not None]
        if (len(selected) + int(a.abandon) != int(a.keep is not None) or any(not v.strip() for v in selected)
                or a.waits_on == 'owner'
                or ((a.option or a.recommend is not None or a.evidence) and not a.question)
                or ((a.copy is not None or a.then is not None or a.sheet) and not a.step)):
            parser.exit(2, f'refused: {forms}; --copy/--then and run sheet options need --step, '
                           '--option/--recommend/--evidence need --question\n')
        if a.step:
            try:
                a.details = step_details(a)
            except ValueError as exc:
                parser.exit(2, f'refused: {exc}\n')
    a.serial_publish = a.command == 'publish' and (a.serial or a.after is not None)
    if not a.serial_publish:
        with ExitStack() as a.locks:
            return execute(a)
    try:
        with gate_signals(cancel_serial_publish), ExitStack() as a.locks:
            return execute(a)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f'failed to clean up serial publish holds: {exc}', file=sys.stderr)
        return 1


def execute(a):
    plan = PLANS[a.command]
    if a.serial_publish:
        plan = (serial_publish, *plan)
    index, effect = step(plan, -1, True)
    checkout_phase = None
    while effect:
        try:
            # Keep a consistent checkout across adjacent Git steps. Sync takes
            # its own lock; gates and waits must not retain the checkout.
            if effect in (serial_publish, queue, hand_over, documents, gates, gate_tip_merge, regate, install, sync_main, ticket,
                          file_staging_step, retarget_stacked, build_previews, try_it_previews, remove_issue_chats, remove_terminals, remove_scratch,
                          pull_request):
                if checkout_phase:
                    checkout_phase.close()
                    checkout_phase = None
            elif not checkout_phase:
                checkout_phase = a.locks.enter_context(ExitStack())
                checkout_phase.enter_context(git_phase(a))
            detail = effect(a)
            if effect is check_records and a.list:
                print(*a.files, a.counts, sep='\n')
                return 0
            if effect is check_retire:
                if a.unchanged or a.mockups or a.abandoned_unmerged:
                    plan = tuple(f for f in plan if f is not verify_merged)
                if not a.close:
                    plan = tuple(f for f in plan if f is not remove_issue_chats)
                if not (CODE and a.close and getattr(a, 'merged_pr', None)):
                    plan = tuple(f for f in plan if f not in (file_staging_step, retarget_stacked))
                if not a.terminal:
                    plan = tuple(f for f in plan if f not in (remove_terminals, remove_scratch))
            result = 'ok'
            if effect in (remove_issue_chats, remove_terminals, remove_scratch) and detail:
                result += ' removed ' + ' '.join(detail)
            if effect is ticket and a.mockups and detail:
                result = 'kept closed' if len(detail) == len(a.tickets) else 'kept closed: ' + ', '.join(detail)
            elif effect is ticket and (a.mockups or a.abandon):
                result = 'kept open'
            elif effect is ticket and a.spec_epic:
                result = 'open for its children'
            elif effect is ticket and a.review:
                if a.ask_ids:
                    result = f"unchanged, waiting on research review ({', '.join(a.ask_ids)})"
                else:
                    result = f"already closed by research Accept ({', '.join(a.accepted_reviews)})"
            elif effect is ticket:
                result = 'closed' if a.close else 'open on hold' if a.waits_on else f"open, waiting on the owner ({', '.join(a.ask_ids)})"
            if effect is remove_branch and a.mockups:
                result = f'archived as {detail}'
            elif effect is remove_branch and a.unchanged:
                result = 'retired a build with no changes'
            if effect not in (approved, queue) and (effect is not remove_issue_chats or detail):
                print(f'{effect.__name__} {target(a, effect)}: {result}', flush=True)
            if effect is push and a.command == 'publish':
                print(f'Commits made in {a.tree} after this point are not in the pull request.', flush=True)
            if effect is pull_request:
                owner_line(a)
        except BaseMoved as moved:
            print(f'{effect.__name__} {target(a, effect)}: {moved}', flush=True)
            plan = plan[:index] + (merge_moved_base, gates) + plan[index:]
            index -= 1
        except (ValueError, KeyError, TypeError, IndexError, OSError, subprocess.SubprocessError,
                SYNC['Refused']) as exc:
            state, _ = step(plan, index, False)
            print(f'{state} at {effect.__name__} {target(a, effect)}: {exc}', file=sys.stderr)
            if isinstance(exc, subprocess.CalledProcessError):
                for data in (exc.stdout, exc.stderr):
                    if data:
                        print(os.fsdecode(data).rstrip(), file=sys.stderr)
            if effect is approved:
                return 2
            if effect is regate:
                print('trial failed; resolve and publish again', file=sys.stderr)
            for label, steps in [('completed', plan[:index]), ('remaining', plan[index:])]:
                print(label + ':', ', '.join(f.__name__ for f in steps) or 'none', file=sys.stderr)
            return 2 if state == 'refused' else 1
        index, effect = step(plan, index, True)
    return 0


if __name__ == '__main__':
    # A live publish can spawn this file after sync-main updates it on disk.
    if len(sys.argv) >= 4 and sys.argv[1] == '_supervise_gate':
        sys.exit(supervise_gate(int(sys.argv[2]), sys.argv[3], map(int, sys.argv[4:])))
    if len(sys.argv) >= 5 and sys.argv[1] == '_supervise_gate_admission':
        sys.exit(supervise_gate(int(sys.argv[2]), sys.argv[3], map(int, sys.argv[5:]),
                                admission_fd=int(sys.argv[4])))
    sys.exit(main())
