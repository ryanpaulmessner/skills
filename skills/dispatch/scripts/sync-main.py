#!/usr/bin/env python3
"""Fast-forward the main checkout without displacing local coordinator records."""
import argparse
import filecmp
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ask
import house_toml


class Refused(ValueError):
    pass


def git(*args, data=None):
    return subprocess.run(['git', *args], input=data, stdout=subprocess.PIPE, check=True).stdout


def line(*args):
    return os.fsdecode(git(*args).rstrip(b'\n'))


def unique_keys(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError('duplicate key')
    return data


def branches(checkout='.'):
    """Return (default, work) in the coordinator checkout, or None for legacy docket."""
    result = subprocess.run(['docket', 'branch', '--json'], cwd=checkout, capture_output=True, text=True)
    if result.returncode:
        if result.returncode == 2 and result.stderr.startswith("error: unknown command 'branch'."):
            return None
        raise Refused(result.stderr.strip() or result.stdout.strip() or 'docket branch --json failed')
    try:
        data = json.loads(result.stdout, object_pairs_hook=unique_keys)
        names = data['default_branch'], data['work_branch']
        for name in names:
            if not isinstance(name, str) or not name.strip() or name.startswith('-') or name == 'HEAD':
                raise ValueError
            git('check-ref-format', 'refs/heads/' + name)
    except (KeyError, TypeError, ValueError, subprocess.CalledProcessError):
        raise Refused('invalid docket branch --json: expected default_branch and work_branch names')
    return names


def remote_tip(branch, checkout='.'):
    ref = 'refs/remotes/origin/' + branch
    try:
        return line('-C', checkout, 'rev-parse', '--verify', '--quiet', ref + '^{commit}')
    except subprocess.CalledProcessError:
        raise Refused(f'missing origin/{branch}; fetch origin and check the work branch')


def main_checkout_mode(work_branch, work_tip, *, dry_run=False):
    path = '.agents/closeout.toml'
    env = None
    scratch = None
    try:
        present = subprocess.run(['git', 'cat-file', '-e', f'{work_tip}^{{commit}}'],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if present.returncode != 0:
            if not dry_run:
                raise Refused(
                    f'missing commit {work_tip} for origin/{work_branch}; check the fetch refspec and retry'
                )
            scratch = Path(tempfile.mkdtemp(prefix='sync-main-cfg-')).resolve()
            env = dict(os.environ,
                       GIT_ALTERNATE_OBJECT_DIRECTORIES=str(Path('.git/objects').resolve()),
                       GIT_OBJECT_DIRECTORY=str(scratch))
            subprocess.run(['git', 'fetch', '-q', '--no-write-fetch-head', '--no-tags', '--refmap=',
                            '--no-auto-maintenance', '--no-recurse-submodules', 'origin', work_branch],
                           env=env, stdout=subprocess.PIPE, check=True)
        entry = os.fsdecode(subprocess.run(['git', 'ls-tree', work_tip, '--', path],
                                           env=env, stdout=subprocess.PIPE, check=True).stdout.rstrip(b'\n'))
        if not entry:
            return 'default_branch'
        mode, kind, blob = entry.split('\t', 1)[0].split()
        if not (mode.startswith('100') and kind == 'blob'):
            raise Refused(f'{path} must be a regular file')
        raw = subprocess.run(['git', 'cat-file', 'blob', blob],
                             env=env, stdout=subprocess.PIPE, check=True).stdout
        data = house_toml.loads(raw.decode('utf-8'))
    except Refused:
        raise
    except (ValueError, subprocess.CalledProcessError) as error:
        raise Refused(f'invalid {path}: {error}') from error
    finally:
        if scratch is not None:
            shutil.rmtree(scratch, ignore_errors=True)
    value = data.get('main_checkout', 'default_branch')
    if value not in ('default_branch', 'work_branch'):
        raise Refused(f'invalid {path}: main_checkout must be "default_branch" or "work_branch"')
    return value


def checkout_base(*, dry_run=False):
    if any(os.environ.get(key) for key in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')):
        raise Refused('explicit Git directory, worktree or index override')
    if line('rev-parse', '--show-toplevel') != str(Path.cwd()) or not Path('.git').is_dir():
        raise Refused('run at the root of the main checkout')
    if Path('.git/MERGE_HEAD').exists():
        raise Refused('merge in progress')
    head, _, advertised = line('ls-remote', '--symref', 'origin', 'HEAD').partition('\n')
    if not head.startswith('ref: refs/heads/'):
        raise Refused('cannot determine origin default branch')
    branch = head.split('/', 2)[2].split('\t')[0]
    default_tip = advertised.partition('\t')[0]
    if not dry_run:
        git('fetch', '-q', '--prune', 'origin')
    default, work = branches() or (branch, branch)
    if default != branch:
        raise Refused('docket default branch differs from origin HEAD')
    target = default_tip
    if work != default:
        ref = 'refs/heads/' + work
        refs = line('ls-remote', '--heads', 'origin', ref).splitlines()
        target = next((row.split('\t')[0] for row in refs if row.endswith('\t' + ref)), None)
        if not target:
            raise Refused(f'missing origin/{work}')
    # A narrow fetch refspec can leave a stale tracking ref even with --prune.
    if not dry_run and remote_tip(work) != target:
        raise Refused(f'stale origin/{work}; check the fetch refspec and retry')
    mode = main_checkout_mode(work, target, dry_run=dry_run) if work != default else 'default_branch'
    expected = work if mode == 'work_branch' and work != default else default
    if line('branch', '--show-current') != expected:
        kind = 'work' if expected == work and work != default else 'default'
        raise Refused(f'expected {kind} branch {expected}')
    return default, work, target


FOLDERS = ('tickets', 'questions', 'steps', 'builds', 'docs/specs')


def managed(path):
    if not any(Path(folder) in path.parents for folder in FOLDERS):
        return False
    if path.parts[0] == 'builds':
        if path.parts[2:3] == ('evidence',):
            return False
        if len(path.parts) == 3 and re.fullmatch(r'gate-fail-[0-9]+\.log', path.name):
            return False
    return True


def scrub(contents):
    home = os.fsencode(Path.home())
    return re.sub(re.escape(home) + rb'(?=/|$|[\s\x22\x27`])', b'~', contents)


def published_copy(path, contents, incoming):
    return contents == incoming or (managed(path) and scrub(contents) == incoming)


def local_records(work_tip=None, *, folders=FOLDERS):
    # Only local edits are candidates. Diffing against work directly would
    # mistake records present only on work for local deletions.
    tracked = git('--no-optional-locks', 'diff', '--no-renames', '--name-only', '-z', 'HEAD', '--', *folders)
    new = git('ls-files', '--others', '--exclude-standard', '-z', '--', *folders)
    files = {Path(os.fsdecode(raw)) for raw in (tracked + new).split(b'\0') if raw}
    files = {path for path in files if managed(path)}
    identical = set()
    if work_tip:
        entries = git('ls-tree', '-rz', work_tip, '--', *folders)
        blobs = {}
        for entry in entries.split(b'\0')[:-1]:
            meta, raw = entry.split(b'\t', 1)
            mode, _, blob = meta.split()
            blobs[Path(os.fsdecode(raw))] = mode, blob
        for path in files:
            if path.resolve() != Path.cwd()/path or path.is_symlink():
                raise Refused(f'unsafe record path: {path}')
            if path not in blobs:
                if not path.exists():
                    identical.add(path)
                continue
            mode, blob = blobs[path]
            if not mode.startswith(b'100'):
                raise Refused(f'not a regular record on work branch: {path}')
            if (path.is_file() and bool(path.stat().st_mode & 0o100) == (mode == b'100755')
                    and published_copy(path, path.read_bytes(), git('cat-file', 'blob', blob))):
                identical.add(path)
    return sorted(files - identical), sorted(identical)


def fresh_receipt(path, target):
    # The live receipt postdates the documents commit it certifies.
    if (len(path.parts) != 3 or path.parts[0] != 'builds' or path.name != 'gates.json'
            or path.resolve() != Path.cwd()/path or not path.is_file()):
        return False
    try:
        tip = json.loads(path.read_bytes())['tip']
        return bool(re.fullmatch('[0-9a-f]{40}', tip)) and line('merge-base', tip, target) == tip
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError):
        return False


def plan(target):
    changes = git('diff', '--raw', '--no-abbrev', '--no-renames', '-z', 'HEAD', target).split(b'\0')
    staged = set(git('diff', '--cached', '--no-renames', '--name-only', '-z').split(b'\0'))
    dirty = set(git('diff', '--no-renames', '--name-only', '-z').split(b'\0'))
    hidden = {entry[2:] for entry in git('ls-files', '-vz').split(b'\0') if entry and entry[:1] != b'H'}
    untracked = git('ls-files', '--others', '--exclude-standard', '-z', '--', *FOLDERS).split(b'\0')
    local = {Path(os.fsdecode(raw)) for raw in staged.union(dirty, untracked) if raw}
    records, paths, messages = {}, {}, []
    for meta, raw in zip(changes[::2], changes[1::2]):
        old, new, _, blob, status = meta[1:].split()
        path = Path(os.fsdecode(raw))
        if path.is_absolute() or '..' in path.parts or '.git' in path.parts:
            raise Refused(f'unsafe path: {path}')
        paths[path] = blob
        for parent in reversed(path.parents):
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise Refused(f'blocking path: {parent}')
        if raw in staged or raw in hidden or b'160000' in (old, new) or path.is_dir():
            raise Refused(f'cannot safely update {path}')
        if raw not in dirty and not (status == b'A' and os.path.lexists(path)):
            continue
        if not managed(path) or not path.is_file() or path.is_symlink() or not new.startswith(b'100'):
            raise Refused(f'local change blocks update: {path}')
        same = published_copy(path, path.read_bytes(), git('cat-file', 'blob', blob))
        records[path] = new + b' ' + blob + b'\t' + raw + b'\0'
        if same or not fresh_receipt(path, target):
            messages.append(('dropped ' if same else 'kept ') + str(path))
    for path in sorted(local.difference(records)):
        if managed(path) and not fresh_receipt(path, target):
            messages.append(f'kept {path}')
    return records, paths, messages


def save(paths, scratch):
    missing = set()
    for path in paths:
        if os.path.lexists(path):
            backup = scratch / path
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, backup, follow_symlinks=False)
        else:
            missing.add(path)
            missing.update(parent for parent in path.parents if not parent.exists())
    return missing


def incoming_copy(path, blob):
    if blob is None or not os.path.lexists(path):
        return True
    if path.is_symlink():
        contents = os.fsencode(os.readlink(path))
    elif path.is_file():
        contents = path.read_bytes()
    else:
        return False
    return git('hash-object', '--stdin', data=contents).strip() == blob


def restore(paths, missing, scratch, head, target):
    current = line('rev-parse', 'HEAD')
    if current == target:
        git('update-ref', 'HEAD', head, target)
    elif current != head:
        raise Refused('HEAD moved concurrently')
    for path, blob in paths.items():
        if path in missing:
            # A new local answer can itself have caused the merge to fail.
            if incoming_copy(path, blob):
                path.unlink(missing_ok=True)
        else:
            backup = scratch / path
            if (not path.is_symlink() and not backup.is_symlink() and path.is_file()
                    and path.stat().st_mode == backup.stat().st_mode
                    and filecmp.cmp(path, backup, shallow=False)):
                continue
            if not incoming_copy(path, blob):
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            # Replace atomically, never unlink a live record or write through a symlink.
            with tempfile.TemporaryDirectory(dir=path.parent) as folder:
                replacement = Path(folder) / 'saved'
                shutil.copy2(backup, replacement, follow_symlinks=False)
                replacement.replace(path)
    for directory in sorted(missing.difference(paths), key=lambda p: -len(p.parts)):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', nargs='?', default='.')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    os.chdir(args.repo)
    with ask.git_lock():
        sync_checkout(args)


def sync_checkout(args):
    default, branch, target = checkout_base(dry_run=args.dry_run)
    if branch != default and line('branch', '--show-current') != branch:
        # Dropping a copy normally means advancing the index underneath it.
        # Leave both intact here; records excludes copies already on this tip.
        if not args.dry_run:
            _, identical = local_records(target)
            for path in identical:
                print(f'already on origin/{branch}; skipped by records: {path}')
        print(f'origin/{branch} {target}; main checkout and local records unchanged')
        return
    scratch = Path(tempfile.mkdtemp(prefix='sync-main-')).resolve()
    try:
        if scratch.is_relative_to(Path.cwd()):
            raise Refused('temporary storage must be outside checkout')
        if args.dry_run:
            os.environ['GIT_ALTERNATE_OBJECT_DIRECTORIES'] = str(Path('.git/objects').resolve())
            os.environ['GIT_OBJECT_DIRECTORY'] = str(scratch)
            git('fetch', '-q', '--no-write-fetch-head', '--no-tags', '--refmap=',
                '--no-auto-maintenance', '--no-recurse-submodules', 'origin', branch)
        sync(target, args.dry_run, scratch)
    except RecoveryFailed as error:
        sys.exit(f'rollback failed: {error}; backups retained in {scratch}')
    except BaseException:
        shutil.rmtree(scratch)
        raise
    shutil.rmtree(scratch)


class RecoveryFailed(Exception):
    pass


# A failed save has no effects to undo. Once saved, every failed phase rolls back.
# state: (effect, on success, on failure)
TRANSACTION = {
    'saved': ('align_index', 'aligned', 'failed'),
    'aligned': ('fast_forward', 'advanced', 'failed'),
    'advanced': ('verify', 'synced', 'failed'),
    'failed': ('rollback', 'restored', 'retain_backups'),
}


def step(state, succeeded):
    _, success, failure = TRANSACTION[state]
    next_state = success if succeeded else failure
    return next_state, TRANSACTION.get(next_state, (None,))[0]


def apply(records, paths, scratch, head, target):
    paths.update({Path('.git/index'): None, Path('.git/ORIG_HEAD'): None})
    missing = save(paths, scratch)

    def align_index():
        # Match incoming index entries so Git leaves live records in place.
        if records:
            git('update-index', '-z', '--index-info', data=b''.join(records.values()))

    def verify():
        if line('rev-parse', 'HEAD') != target:
            raise Refused('HEAD does not match origin')
        for path in records:
            saved = (scratch / path).read_bytes()
            if path.is_symlink() or path.read_bytes() != saved:
                raise Refused(f'record changed: {path}')
            incoming = git('cat-file', 'blob', paths[path])
            if saved != incoming and published_copy(path, saved, incoming):
                with tempfile.TemporaryDirectory(dir=path.parent) as folder:
                    replacement = Path(folder) / 'published'
                    replacement.write_bytes(incoming)
                    replacement.replace(path)

    effects = {
        'align_index': align_index,
        'fast_forward': lambda: git('merge', '--ff-only', '--no-autostash', '--no-overwrite-ignore', target),
        'verify': verify,
        'rollback': lambda: restore(paths, missing, scratch, head, target),
    }
    state, effect = 'saved', TRANSACTION['saved'][0]
    while effect:
        try:
            effects[effect]()
        except BaseException as error:
            failure = error
            state, effect = step(state, False)
        else:
            state, effect = step(state, True)
    if state == 'retain_backups':
        raise RecoveryFailed(failure)
    if state == 'restored':
        sys.exit(f'failed; restored checkout: {failure}')


def sync(target, dry_run, scratch):
    head = line('rev-parse', 'HEAD')
    if head == target:
        print('already level', head)
        return
    if line('merge-base', head, target) != head:
        raise Refused('not a fast-forward')
    records, paths, messages = plan(target)
    if not dry_run:
        apply(records, paths, scratch, head, target)
    for message in messages:
        print(message)
    print('would sync' if dry_run else 'synced', target)


if __name__ == '__main__':
    try:
        main()
    except (Refused, subprocess.CalledProcessError, OSError) as error:
        print('refused:', error, file=sys.stderr)
        sys.exit(2)
