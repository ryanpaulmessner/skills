"""tmux process adapter and private, atomic registry. No shell commands from config."""
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import signal
import sys
import tempfile
import time
import uuid


def state_dir():
    return Path(os.environ.get('DEVSERVE_STATE_DIR') or
                str(Path(os.environ.get('XDG_STATE_HOME', str(Path.home() / '.local/state'))) / 'devserve'))


def read_env_file(path):
    """Parse a dotenv subset. Returns (values, dynamic keys); errors name lines/keys, never values."""
    status = Path(path).stat()
    if status.st_uid != os.getuid() or status.st_mode & 0o077:
        raise ValueError('env_file must be owned by you and mode 0600')
    values, dynamic = {}, set()
    for number, raw in enumerate(Path(path).read_text(encoding='utf-8').splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('export '):
            line = line[7:].lstrip()
        match = re.match(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*', line)
        if not match:
            raise ValueError(f'env_file line {number}: expected KEY=VALUE')
        key, rest = match.group(1), line[match.end():]
        if key.startswith('DEVSERVE_') or key == 'NOTIFY_SOCKET':
            raise ValueError(f'env_file line {number}: reserved variable {key}')
        if rest[:1] == "'":
            end = rest.find("'", 1)
            if end < 0:
                raise ValueError(f'env_file line {number}: unmatched quote')
            value, tail = rest[1:end], rest[end + 1:]
        elif rest[:1] == '"':
            chars, index = [], 1
            while index < len(rest) and rest[index] != '"':
                if rest[index] == '\\' and index + 1 < len(rest):
                    index += 1
                    chars.append({'n': '\n', 't': '\t', 'r': '\r'}.get(rest[index], rest[index]))
                else:
                    chars.append(rest[index])
                index += 1
            if index >= len(rest):
                raise ValueError(f'env_file line {number}: unmatched quote')
            value, tail = ''.join(chars), rest[index + 1:]
            if '$' in rest[1:index] or '`' in rest[1:index]:
                dynamic.add(key)
        else:
            value, tail = re.split(r'\s+#', rest, maxsplit=1)[0].strip(), ''
            if '$' in value or '`' in value:
                dynamic.add(key)
        if tail.strip() and not tail.strip().startswith('#'):
            raise ValueError(f'env_file line {number}: unexpected text after the value')
        values[key] = value
    return values, dynamic


def read_env(path):
    """Literal dotenv subset; never execute shell substitutions or expose values in errors."""
    values, dynamic = read_env_file(path)
    if dynamic:
        raise ValueError(f'env_file values for {", ".join(sorted(dynamic))} use substitution; '
                         'set env_file_export = false and let the app load its own env file')
    return values


class Backend:
    FORMAT = '#{window_id}\t#{window_name}\t#{pane_pid}\t#{pane_dead}\t#{pid}\t#{pane_id}\tx#{@devserve}'

    def __init__(self, core):
        self.d = core
        self.root = state_dir()
        self.path = self.root / 'previews.json'

    def _check_dir(self):
        stat = self.root.stat()
        if stat.st_uid != os.getuid() or stat.st_mode & 0o077:
            raise ValueError('devserve state directory must be private and owned by you (0700)')

    def ensure(self):
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self._check_dir()

    @contextlib.contextmanager
    def locked(self, name='state.lock'):
        self.ensure()
        with open(self.root / name, 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def _known_entry(self, unit, entry):
        return (isinstance(entry, dict) and entry.get('unit') == unit and
                isinstance(entry.get('app'), str) and
                bool(re.fullmatch(r'[a-z][a-z0-9_]{0,19}', entry['app'])) and
                isinstance(entry.get('worktree'), str) and
                self.d.names(entry['app'], entry['worktree']) == (unit, entry.get('database')))

    def read(self):
        if not self.path.exists():
            return {}
        self._check_dir()
        data = json.loads(self.path.read_text())
        if not isinstance(data, dict):
            raise ValueError('invalid tmux registry')
        if 'version' in data:
            if data.get('version') != 1 or not isinstance(data.get('previews'), dict):
                raise ValueError('invalid tmux registry')
            entries = data['previews']
        else:
            entries = data
        expected_socket = os.environ.get('DEVSERVE_TMUX_SOCKET', '')
        for unit, entry in entries.items():
            if self._known_entry(unit, entry) and 'socket' in entry and entry['socket'] != expected_socket:
                raise ValueError('tmux registry belongs to another socket; use its DEVSERVE_TMUX_SOCKET')
        return entries

    def update(self, unit, entry=None, **fields):
        with self.locked():
            entries = self.read()
            if entry is not None:
                entries[unit] = entry
            elif fields:
                entries[unit].update(fields)
            else:
                entries.pop(unit, None)
            fd, name = tempfile.mkstemp(dir=self.root, prefix='.previews-')
            try:
                with os.fdopen(fd, 'w') as stream:
                    json.dump({'version': 1, 'previews': entries}, stream, sort_keys=True, indent=1)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(name, self.path)
            finally:
                Path(name).unlink(missing_ok=True)

    def tmux(self, *args):
        socket = os.environ.get('DEVSERVE_TMUX_SOCKET')
        base = ['tmux'] + (['-S' if '/' in socket else '-L', socket] if socket else [])
        return self.d.run(base + list(args), env={k: v for k, v in os.environ.items() if k != 'TMUX'})

    def windows(self):
        try:
            output = self.tmux('list-windows', '-t', '=devserve', '-F', self.FORMAT)
        except ValueError:
            return {}
        return {parts[0]: parts[1:] for line in output.splitlines() if (parts := line.split('\t'))}

    def pane_active(self, target):
        try:
            return self.tmux('display-message', '-p', '-t', target, '#{pane_dead}') == '0'
        except (ValueError, FileNotFoundError):
            return False

    def owned_window(self, entry, windows):
        window = windows.get(entry.get('window'))
        if window:
            name, pid, dead, server, pane, token = window
            # tmux 3.8 clears pane_pid on exit even with remain-on-exit.
            # pane_id survives exit; older registry entries predate that field.
            pid_matches = pid == str(entry['pid']) or (dead == '1' and pid == '')
            expected = (entry['unit'].removesuffix('.service'), str(entry['server']),
                        entry.get('pane', pane), 'x' + entry['token'])
            if not pid_matches or (name, server, pane, token) != expected:
                raise ValueError('tmux window identity changed; refusing to touch it or its database')
        return window

    def rows(self):
        entries = self.read()
        if not entries:
            return []
        windows = self.windows()
        rows = []
        for unit, entry in entries.items():
            if not self._known_entry(unit, entry):
                continue
            if 'token' in entry:
                window = self.owned_window(entry, windows)
                alive = bool(window and window[2] == '0')
                state = entry['state']
                if not alive and state in ('starting', 'running'):
                    state, _ = self.d.step(state, 'error')
                rows.append(dict(entry, state=state, pid=entry.get('pid', 0) if alive else 0,
                                 missing=not Path(entry['worktree']).is_dir(), _registry='tmux'))
            else:
                window = windows.get(entry.get('window'))
                alive = bool(window and window[0] == unit.removesuffix('.service') and
                             window[3] == str(entry.get('server')) and
                             window[1] == str(entry.get('pane_pid')) and window[2] == '0')
                state = entry['state']
                if not alive and state in ('starting', 'running'):
                    state, _ = self.d.step(state, 'down')
                rows.append(dict(entry, state=state, pid=entry.get('pane_pid', 0) if alive else 0,
                                 missing=not Path(entry['worktree']).is_dir(), _registry='tmux'))
        return rows

    def log_path(self, unit):
        return self.root / 'logs' / (unit.removesuffix('.service') + '.log')

    def launch(self, meta):
        unit = meta['unit']
        meta = dict(meta, backend='tmux', token=uuid.uuid4().hex,
                    socket=os.environ.get('DEVSERVE_TMUX_SOCKET', ''), previous=meta['state'],
                    state=self.d.step(meta['state'], 'up')[0])
        self.update(unit, entry=meta)
        argv = [sys.executable, str(Path(self.d.__file__).resolve()), '_tmux_worker', str(self.root), unit, meta['socket']]
        try:
            try:
                self.tmux('has-session', '-t', '=devserve')
                exists = True
            except ValueError:
                exists = False
            command = ['new-window', '-t', '=devserve:'] if exists else ['new-session', '-s', 'devserve']
            output = self.tmux(*command, '-d', '-P', '-F', self.FORMAT, '-n', unit.removesuffix('.service'), '--', *argv)
            window, _, pid, _, server, pane, _ = output.split('\t')
            self.tmux('set-option', '-w', '-t', window, '@devserve', meta['token'])
            for option, value in (('remain-on-exit', 'on'), ('automatic-rename', 'off'), ('allow-rename', 'off')):
                self.tmux('set-option', '-w', '-t', window, option, value)
            self.update(unit, window=window, pane=pane, pid=int(pid), server=int(server))
        except BaseException:
            self.update(unit, state=self.d.step('starting', 'error')[0])
            raise

    def wait_exit(self, unit):
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if not next(r for r in self.rows() if r['unit'] == unit)['pid']:
                return
            time.sleep(0.05)
        raise ValueError('tmux worker did not stop; database retained')

    def down(self, row, drop, quiet=False):
        # Re-observe before signalling: never trust a PID read by an earlier ls.
        current = self.read()[row['unit']]
        if not current.get('token') or (current.get('window') and not current.get('pane')):
            raise ValueError(
                f'preview {row["unit"]} lacks a house ownership token/pane id; '
                'stop or remove it with the installed devserve command (~/.local/bin/devserve)'
            )
        window = self.owned_window(current, self.windows())
        if window and window[2] == '0':
            os.kill(current['pid'], signal.SIGTERM)
            self.wait_exit(row['unit'])
        window = self.owned_window(current, self.windows())
        if window:
            self.tmux('kill-window', '-t', current['window'])
        state = self.read()[row['unit']]['state']
        target, _ = self.d.step(state, 'down')
        self.update(row['unit'], state=target)
        if drop:
            self.d.step(target, 'drop')
            # Load secrets only in the cleanup process, never into the tmux server.
            self.d.run([sys.executable, str(Path(self.d.__file__).resolve()), '_tmux_drop',
                        str(self.root), row['unit']])
            self.update(row['unit'])
            self.log_path(row['unit']).unlink(missing_ok=True)
        if not quiet:
            print(row['unit'] + (' removed' if drop else ' stopped (database kept)'))

    def logs(self, row, follow):
        argv = ['tail', '-n', '100'] + (['-f'] if follow else []) + [str(self.log_path(row['unit']))]
        os.execvp(argv[0], argv)

    def worker(self, unit, drop=False):
        deadline = time.monotonic() + 10
        while True:
            meta = self.read()[unit]
            if drop or 'window' in meta:
                break
            if meta['state'] == 'failed' or time.monotonic() >= deadline:
                return 1
            time.sleep(0.02)
        if drop:
            tools, _ = self.d.secret_env(meta['config'])
            self.d.drop_database(meta, env=self.d.tool_environment(tools))
            return 0
        os.environ.update(meta['config']['env'])
        log_file = self.log_path(unit)
        log_file.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(log_file, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
        os.dup2(fd, 1)
        os.dup2(fd, 2)
        os.close(fd)
        meta['state'] = meta['previous']
        return self.d.worker(meta, publish=lambda state: self.update(unit, state=state), tmux=True)
