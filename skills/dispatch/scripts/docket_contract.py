#!/usr/bin/env python3
"""Check or declare Dispatch's support for Docket's consumer contract."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


VERSION = 1
PICKUP_VALUES = {
    'build_blocked', 'build_error', 'building', 'granted', 'held', 'in_review', 'map',
    'needs_design', 'turn_ended', 'unclaimed', 'waiting_for_slot', 'waiting_for_undo', 'waiting_on_you',
}
LAUNCHER_FIELDS = {
    'ready --go': {'hold', 'id', 'labels', 'pickup', 'stale_claim', 'status', 'title', 'why'},
    'capacity': {'granted', 'ids', 'launching', 'next', 'remaining', 'running', 'status', 'waiting'},
    'capacity.granted[]': {'admission', 'expires', 'id', 'job', 'ticket'},
    'capacity.granted[].admission': {'target', 'tip'},
    'capacity.launching[]': {'id', 'ticket'},
    'capacity.waiting[]': {'job', 'ticket'},
    'slot ask': {'state'},
    'slot redeem': {'launch', 'state'},
    'slot redeem.launch': {'admission', 'id', 'job', 'ticket'},
    'slot redeem.launch.admission': {'id', 'target', 'tip'},
    'slot redeem --self': {'admission', 'id', 'job', 'state', 'ticket'},
    'slot redeem --self.admission': {'id', 'target', 'tip'},
    'stalled': {'board', 'finished_epics', 'go_outside_queue', 'needs_attention', 'needs_design',
                'parked_holds', 'skipped', 'skipped_builds', 'stale_holds', 'tickets', 'unreported',
                'unreported_reason'},
    'stalled.finished_epics[]': {'id'},
    'stalled.go_outside_queue[]': {'id'},
    'stalled.needs_attention[]': {'id'},
    'stalled.needs_design[]': {'id'},
    'stalled.parked_holds.*': {'parked_repo', 'ready_to_resume'},
    'stalled.skipped_builds[]': {'id'},
    'stalled.stale_holds[]': {'id', 'other_open_ask', 'pull_request_is_the_ask', 'reason'},
    'stalled.tickets[]': {'accounted', 'id'},
    'stalled.tickets[].accounted': {'kind', 'reason', 'root', 'terminal', 'why'},
    'stalled.unreported[]': {'id', 'report'},
}


class ContractError(ValueError):
    pass


def string_set(value, label):
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ContractError(f'{label}: expected a list of strings')
    return set(value)


def check():
    command = 'docket contract --json'
    try:
        result = subprocess.run(command.split(), capture_output=True, text=True, timeout=30)
        if result.returncode:
            raise ContractError(f'{command} exited {result.returncode}: {result.stderr.strip()}')
        contract = json.loads(result.stdout)
    except (OSError, subprocess.TimeoutExpired, UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError(f'could not read {command}: {exc}') from exc
    if not isinstance(contract, dict):
        raise ContractError('expected a contract object')
    version = contract.get('version')
    if type(version) is not int or version != VERSION:
        raise ContractError(f'unsupported contract version {version!r}; Dispatch supports {VERSION}')
    fields = contract.get('launcher_fields')
    if not isinstance(fields, dict):
        raise ContractError('launcher_fields: expected an object')

    gaps = []
    unknown = string_set(contract.get('pickup_values'), 'pickup_values') - PICKUP_VALUES
    if unknown:
        gaps.append(f'unknown pickup value(s): {", ".join(sorted(unknown))}')
    for command, used in LAUNCHER_FIELDS.items():
        listed = string_set(fields.get(command, []), f'launcher_fields {command}')
        missing = used - listed
        if missing:
            gaps.append(f'{command}: missing field(s): {", ".join(sorted(missing))}')
    if gaps:
        raise ContractError('\n'.join(gaps))
    return version


def issue_chat_executable():
    launcher = Path(__file__).resolve().with_name('coordinator-start')
    try:
        executable = launcher.resolve(strict=True)
        if executable.is_file():
            help_result = subprocess.run([executable, '--help'], capture_output=True,
                                         text=True, timeout=10)
            if help_result.returncode == 0 and re.search(r'^\s*--issue(?:\s|$)', help_result.stdout, re.M):
                return executable
    except (OSError, RuntimeError, UnicodeError, subprocess.TimeoutExpired):
        pass
    return None


def newer_declaration(path):
    """The version of a valid declaration newer than this Dispatch supports, else None."""
    try:
        recorded = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    version = recorded.get('version') if isinstance(recorded, dict) else None
    return version if type(version) is int and version > VERSION else None


def declare(version):
    """Record a checked version and the capability of the launcher in this checkout."""
    # Docket resolves this path relative to HOME, not XDG_CONFIG_HOME.
    path = Path.home() / '.config/docket/consumer-contract/launcher.json'
    for place in (path.parent.parent, path.parent, path):
        if place.is_symlink():
            raise ContractError(f'refusing to write the declaration through a symlink: {place}')
    newer = newer_declaration(path)
    if newer is not None:
        print(f'warning: {path} declares version {newer} > {version}; leaving unchanged', file=sys.stderr)
        return
    executable = issue_chat_executable()
    declaration = {'version': version, 'issue_chat': executable is not None}
    if executable is not None:
        declaration['executable'] = str(executable)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            staged = Path(temp) / path.name
            staged.write_text(json.dumps(declaration, separators=(',', ':')) + '\n', encoding='utf-8')
            staged.replace(path)
    except OSError as exc:
        raise ContractError(f'could not write {path}: {exc}') from exc
    if executable is None:
        print('docket-contract: issue chat not declared; could not verify coordinator-start --issue',
              file=sys.stderr)
    print(f'Declared Docket consumer contract v{version} in {path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('check', 'declare'))
    args = parser.parse_args()
    try:
        version = check()
        if args.mode == 'declare':
            declare(version)
        else:
            print(f'Docket consumer contract v{version}: compatible with Dispatch')
    except ContractError as exc:
        print(f'docket-contract: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
