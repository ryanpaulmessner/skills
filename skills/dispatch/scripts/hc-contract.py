#!/usr/bin/env python3
"""Check Dispatch's live Herdr CLI contract on disposable local terminals."""

import base64
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from uuid import uuid4

from hc_version import hc_version


def call_shape(argv):
    """The command, flag set (including `--`), and label count for worker runs."""
    options = []
    for arg in argv[1:]:
        if arg.startswith('-'):
            options.append(arg.split('=', 1)[0])
        if arg == '--':
            break
    flags = set(options)
    # Worker launches share a flag set but use one more label in scratch mode.
    labels = options.count('--label') if argv[0] == 'run' and '--parent' in flags else 0
    return argv[0], frozenset(flags), labels


# Every entry must execute successfully in a live run; test_hc_calls.py uses
# this same inventory to reject a caller with a new combination of options.
COVERED_SHAPES = frozenset(call_shape(spec.split()) for spec in (
    '--version',
    'exec --', 'exec --json -i --',
    'run --bg --json --parent --cwd --label --label --label --',  # worker
    'run --bg --json --parent --cwd --label --label --label --label --',  # worker --scratch
    'run --bg --json --name --cwd --label --outlive-parent --',
    'run --bg --name --label --no-notify --',
    'ls --json', 'ls --label --json', 'ls --all --json', 'ls --all --label --json',
    'get --json', 'get', 'send', 'read --lines', 'read --json',
    'keys', 'keys --', 'label', 'interrupt', 'wait --timeout --json', 'kill', 'rm',
))


def describe(shape):
    cmd, flags, labels = shape
    options = sorted([*(flags - {'--'}), *(['--label'] * max(0, labels - 1))])
    return ' '.join((cmd, *options, *(['--'] if '--' in flags else [])))


# A canonical tty keeps Escape in the input line. Acknowledging that *exact*
# line checks both keys forms, not just the PTY's own echo. The OSC 7501 msg
# is base64 for "probe"; emit it only after checking wait on a plain program.
SHELL = r'''while IFS= read -r line; do
    if [ "$line" = "$(printf '\033k\033')" ]; then
        printf '\033]7501;state=working:app=hc-contract:msg=cHJvYmU=\033\\'
        printf 'keys received\n'
    else
        printf 'received: %s\n' "$line"
    fi
done'''
EXIT_ON_INTERRUPT = ('import signal, sys; signal.signal(signal.SIGINT, lambda *_: sys.exit(42)); '
                     'print("ready", flush=True); signal.pause()')
CLEANUP_TICKET = 'sk-d0k-check'


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


class Probe:
    def __init__(self):
        self.exercised = set()
        self.failures = []

    def version(self):
        version = hc_version()
        self.exercised.add(call_shape(('--version',)))
        return version

    def hc(self, *args, missing_ok=False, stdin=None):
        call = f'hc {args[0]}'
        env = None
        if args[0] == 'wait':
            # Check the explicit target, not messages to the caller.
            env = os.environ.copy()
            env.pop('HC_TERMINAL_ID', None)
        try:
            reply = subprocess.run(['hc', *args], capture_output=True, text=True,
                                   errors='replace', timeout=12 if args[0] == 'interrupt' else 5,
                                   env=env, input=stdin)
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError(f'{call}: {exc}') from exc
        if missing_ok and reply.returncode == 3:  # hc not_found
            return
        if reply.returncode:
            raise ValueError(f'{call}: exit {reply.returncode}: {reply.stderr.strip()}')
        self.exercised.add(call_shape(args))
        return reply.stdout

    def object_reply(self, *args, **kwargs):
        try:
            reply = json.loads(self.hc(*args, **kwargs))
        except json.JSONDecodeError as exc:
            raise ValueError(f'hc {args[0]}: invalid JSON') from exc
        require(isinstance(reply, dict), f'hc {args[0]}: expected a JSON object')
        return reply

    def listing(self, *flags):
        call = describe(call_shape(('ls', *flags)))
        rows = self.object_reply('ls', *flags, '--json').get('terminals')
        require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
                f'hc {call}: expected a list of terminal objects')
        return rows

    def cleanup(self, target):
        # Kill or remove only names we generated or addresses verified by get.
        for operation in ('kill', 'rm'):
            try:
                self.hc(operation, target, missing_ok=True)
            except ValueError as exc:
                self.failures.append(f'{exc} (cleanup: {target})')

    def screen_contains(self, address, expected, error):
        # A marker can arrive between the input call's reply and the screen update.
        deadline = time.monotonic() + 2
        while expected not in self.hc('read', '--lines', '0', address).splitlines():
            require(time.monotonic() < deadline, error)
            time.sleep(0.02)


def check_exec(probe):
    help_line = '  --session-id SESSION\n'
    require(probe.hc('exec', '--', 'printf', '%s', help_line) == help_line,
            'hc exec: expected plain stdout')
    payload = 'hc stdin\n'
    reply = probe.object_reply('exec', '--json', '-i', '--', 'sh', '-c',
                               'read -r line; printf "%s\\n" "$line"; printf "hc stderr\\n" >&2',
                               stdin=payload)
    try:
        stdout = base64.b64decode(reply['stdout'], validate=True)
        stderr = base64.b64decode(reply['stderr'], validate=True)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError('hc exec --json -i: expected base64 stdout and stderr') from exc
    require(type(reply.get('code')) is int and reply['code'] == 0
            and stdout == payload.encode() and stderr == b'hc stderr\n',
            'hc exec --json -i: expected exit 0, forwarded stdin on stdout and distinct stderr')


def launched(row):
    address = row.get('address')
    require(isinstance(address, str) and address and row.get('state') == 'live',
            'hc run: expected a live terminal address')
    return address


def fields_match(row, **expected):
    return isinstance(row, dict) and all(key in row and row[key] == value
                                         for key, value in expected.items())


def check_terminal(probe, name, cwd, labels, selectors):
    command = ['sh', '-c', SHELL]
    row = probe.object_reply('run', '--bg', '--json', '--name', name, '--cwd', cwd,
                             '--outlive-parent', *selectors, '--', *command)
    address = launched(row)
    expected = dict(address=address, name=name, state='live', cwd=cwd)
    rows = probe.listing('--label', f'contract={name}')
    require(len(rows) == 1 and fields_match(rows[0], **expected),
            'hc ls --label: expected the one live check terminal')
    for rows in (probe.listing(), probe.listing('--all')):
        require(any(fields_match(row, **expected) for row in rows),
                'hc ls: missing the live check terminal or its address/name/state/cwd')
    row = probe.object_reply('get', address, '--json')
    found_labels = row.get('labels')
    require(fields_match(row, **expected, die_with_parent=False, argv=command)
            and fields_match(found_labels, **labels),
            'hc get: expected a live terminal with the check labels, cwd and argv')

    label = 'contract-extra'
    probe.hc('label', address, f'{label}=present')
    require(fields_match(probe.object_reply('get', address).get('labels'), **{label: 'present'}),
            'hc label: setting a label was not visible in hc get')
    probe.hc('label', address, f'{label}=')
    row = probe.object_reply('get', address)
    found_labels = row.get('labels')
    require(fields_match(row, **expected) and fields_match(found_labels, **labels)
            and label not in found_labels,
            'hc label: expected the check terminal without the cleared label in hc get')
    require(not probe.listing('--label', f'contract={name}', '--label', f'{label}=present'),
            'hc ls --label: expected all of the supplied labels to match')

    probe.hc('send', address, name)
    wait = probe.object_reply('wait', address, '--timeout', '1', '--json')
    require(wait.get('terminal') == address and wait.get('reason') == 'timeout'
            and wait.get('ended') is False,
            f'hc wait: expected a timeout on the live terminal; got {json.dumps(wait, sort_keys=True)}')
    expected_text = f'received: {name}'
    probe.screen_contains(address, expected_text, 'hc read: missing the shell reply to hc send')
    require(expected_text in probe.hc('read', '--lines', '100', address).splitlines(),
            'hc read --lines 100: missing the shell reply')
    read = probe.object_reply('read', address, '--json')
    text = read.get('text')
    require(read.get('complete') is True and isinstance(text, str) and expected_text in text.splitlines(),
            'hc read --json: expected a complete screen with the shell reply')

    probe.hc('keys', address, 'esc')
    probe.hc('keys', address, '--', 'k', 'esc', 'enter')
    probe.screen_contains(address, 'keys received', 'hc keys: missing the key sequence acknowledgement')
    row = probe.object_reply('get', address, '--json')
    foreground = row.get('foreground')
    require(fields_match(row.get('status'), state='working', app='hc-contract', msg='probe')
            and type(row.get('turn')) is int and row['turn'] >= 0
            and fields_match(foreground, argv=command)
            # macOS runs /bin/sh as bash, and hc reports the running name.
            and foreground.get('name') in ('sh', 'bash'),
            'hc get: expected turn, reported status and foreground command')
    require(any(fields_match(row, address=address, status='working')
                for row in probe.listing('--all')),
            'hc ls --all: expected the terminal status as a string')
    return address


def check_child(probe, parent, cwd, name, *, extra_label=False):
    # The explicit-parent caller supplies no name. Discover a lost launch reply
    # with the nonce label, then independently verify ownership before cleanup.
    argv = [sys.executable, '-c', EXIT_ON_INTERRUPT]
    selector = f'contract={name}-child'
    labels = {'ticket': CLEANUP_TICKET, 'scratch': '1', 'contract': f'{name}-child'}
    # Keep both disposable probes marked scratch while exercising both label counts.
    if extra_label:
        labels['runner.worker'] = 'contract'
    selectors = [arg for key, value in labels.items() for arg in ('--label', f'{key}={value}')]
    address = None
    try:
        row = probe.object_reply('run', '--bg', '--json', '--parent', parent, '--cwd', cwd,
                                 *selectors, '--', *argv)
        candidate = launched(row)
        info = probe.object_reply('get', candidate, '--json')
        require(fields_match(info, address=candidate, argv=argv, parent=parent, cwd=cwd,
                             state='live', die_with_parent=True)
                and fields_match(info.get('labels'), **labels),
                'hc run --parent: expected a live child with the explicit parent, labels and cwd')
        address = candidate
        probe.screen_contains(address, 'ready', 'hc interrupt: child never became ready')
        probe.hc('interrupt', address)
        row = probe.object_reply('get', address, '--json')
        require(fields_match(row, address=address, cwd=cwd, state='finished', reason='exited',
                             exit_code=42, signal=None) and type(row.get('finished_ms')) is int,
                'hc interrupt: expected the child to handle SIGINT and exit 42')
        expected = dict(address=address, parent=parent, cwd=cwd, state='finished')
        all_rows = probe.listing('--all')
        labelled = probe.listing('--all', '--label', selector)
        require(any(fields_match(row, **expected) for row in all_rows)
                and len(labelled) == 1 and fields_match(labelled[0], **expected)
                and not probe.listing('--label', selector),
                'hc ls --all: expected the finished child only with --all (including with --label)')
    finally:
        if address is None:
            try:
                matches = probe.listing('--all', '--label', selector)
                for row in matches:
                    candidate = row.get('address')
                    if not isinstance(candidate, str) or not candidate:
                        continue
                    info = probe.object_reply('get', candidate, '--json')
                    if (fields_match(info, address=candidate, argv=argv, parent=parent, cwd=cwd)
                            and fields_match(info.get('labels'), **labels)):
                        probe.cleanup(candidate)
            except ValueError as exc:
                probe.failures.append(f'{exc} (child cleanup: {selector})')
        else:
            probe.cleanup(address)


def check_plain_run(probe, name, selectors):
    try:
        row = probe.object_reply('run', '--bg', '--name', name, '--no-notify', *selectors,
                                 '--', 'sh', '-c', 'exit 0')
        require(launched(row) and row.get('name') == name, 'hc run --bg: expected the launch record')
    finally:
        probe.cleanup(name)


def main():
    probe = Probe()
    try:
        version = probe.version()
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        sys.exit(f'hc contract failed: hc --version: {exc}')

    name = f'hc-contract-{uuid4().hex[:16]}'
    labels = {'ticket': CLEANUP_TICKET, 'scratch': '1', 'contract': name}
    selectors = [arg for key, value in labels.items() for arg in ('--label', f'{key}={value}')]
    try:
        check_exec(probe)
        with TemporaryDirectory(prefix='hc-contract-') as directory:
            cwd = os.path.realpath(directory)
            try:
                address = check_terminal(probe, name, cwd, labels, selectors)
                check_child(probe, address, cwd, name)
                check_child(probe, address, cwd, name, extra_label=True)
            finally:
                # Use our unique name even if run allocated a terminal but lost its reply.
                probe.cleanup(name)
        check_plain_run(probe, f'{name}-bg', selectors)
        for tag in (name, f'{name}-child'):
            require(not probe.listing('--all', '--label', f'contract={tag}'),
                    f'hc ls --all --label: check terminal {tag} still listed after cleanup')
        require(probe.exercised == COVERED_SHAPES,
                'live coverage differs from COVERED_SHAPES: '
                + ', '.join(sorted(map(describe, probe.exercised ^ COVERED_SHAPES))))
    except (OSError, ValueError) as exc:
        probe.failures.insert(0, str(exc))
    if probe.failures:
        sys.exit('hc contract failed: ' + '\n'.join(probe.failures))
    print(f'{version} contract passed: {len(COVERED_SHAPES)} call shapes ({address} removed)')


if __name__ == '__main__':
    main()
