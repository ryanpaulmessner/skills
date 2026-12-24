#!/usr/bin/env python3
"""Preview or apply a sweep of Git worktrees."""
import argparse
from collections import Counter
from contextlib import closing, ExitStack
from dataclasses import dataclass, replace
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import house_toml
import loop_record
from docket_query import config_path


@dataclass(frozen=True)
class Tree:
    path: Path
    tip: str
    branch: str
    locked: bool = False
    prunable: bool = False


@dataclass(frozen=True)
class Loop:
    path: Path
    open: bool
    checkout: Path


@dataclass(frozen=True)
class Decision:
    action: str
    reason: str
    untracked_groups: tuple[tuple[str, int], ...] = ()


# Ordered guards for an inspected worktree. Only the adapter executes actions.
RULES = (
    ('main', 'keep', 'main checkout'),
    ('locked', 'keep', 'locked worktree'),
    ('live', 'keep', 'live Herdr terminal'),
    ('unknown terminals', 'keep', 'cannot verify Herdr terminals'),
    ('current', 'keep', 'current working directory'),
    ('open record', 'keep', 'named by an open loop record'),
    ('detached', 'keep', 'detached HEAD'),
    ('protected', 'keep', 'base branch'),
    ('unpublished missing', 'keep', 'missing worktree with commits not on any remote branch'),
    ('prunable', 'prune', 'missing worktree (prunable registration)'),
    ('unsafe path', 'keep', 'missing or unsafe worktree path'),
    ('index', 'keep', 'hidden or unmerged index entries'),
    ('operation', 'keep', 'Git operation in progress'),
    ('changes', 'keep', 'uncommitted changes'),
    ('untracked', 'keep', 'untracked or ignored files'),
    ('merged', 'remove', 'merged into the remote base'),
    ('unpublished', 'keep', 'commits not on any remote branch'),
    ('unknown base', 'keep', 'remote base not available'),
    ('recorded', 'keep', 'worktree named by a loop record'),
    ('not legacy', 'keep', 'unmerged and not at a legacy sibling path'),
    ('destination', 'keep', 'migration destination already exists or is unsafe'),
    ('no migration', 'keep', 'unmerged; use --move to migrate'),
    ('migration', 'move', 'on a remote branch, clean and idle'),
)


def decide(facts):
    return next(Decision(action, reason) for flag, action, reason in RULES if flag in facts)


def command(*args, **kwargs):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs).stdout


def git(repo, *args, **kwargs):
    return os.fsdecode(command('git', '-C', repo, *args, **kwargs)).removesuffix('\n')


def worktrees(repo):
    result = []
    for record in git(repo, 'worktree', 'list', '--porcelain', '-z').split('\0\0'):
        if record:
            fields = dict(item.partition(' ')[::2] for item in record.split('\0') if item)
            result.append(Tree(Path(fields['worktree']), fields.get('HEAD', ''), fields.get('branch', ''),
                               'locked' in fields, 'prunable' in fields))
    return result


def within(path, tree):
    return path == tree or tree in path.parents


def terminal_paths():
    """Cover launch cwd and the current foreground cwd; fail closed if Herdr can't answer."""
    paths = []
    rows = json.loads(command('hc', 'ls', '--all', '--json', timeout=10))['terminals']
    if not isinstance(rows, list):
        raise ValueError('invalid hc terminal list')
    for row in rows:
        address = row['address']
        if '/' in address or row['state'] == 'finished':
            continue
        info = json.loads(command('hc', 'get', address, '--json', timeout=10))
        if info['address'] != address or info['state'] not in ('live', 'finished'):
            raise ValueError('invalid hc terminal detail')
        if info['state'] == 'finished':
            continue
        launch = row['cwd'] or info['cwd']
        foreground = (info.get('foreground') or {}).get('cwd')
        if not launch and not foreground:
            raise ValueError(f'missing hc working directory for {address}')
        for cwd in (row['cwd'], info['cwd'], foreground):
            if not cwd:
                continue
            path = Path(cwd)
            if not path.is_absolute():
                raise ValueError('invalid hc working directory')
            paths.append((address, path.resolve()))
    return paths


ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError,
          sqlite3.Error, subprocess.SubprocessError)


def terminal_snapshot():
    try:
        return terminal_paths()
    except ERRORS as exc:
        print(f'worktree sweep: cannot verify Herdr terminals: {error_text(exc)}', file=sys.stderr)
        return None


def idle_issue(tree, terminals):
    if terminals is None:
        return 'cannot verify Herdr terminals'
    for addr, cwd in terminals:
        if within(cwd, tree):
            return f'live Herdr terminal {addr}'
    return ''


def refs(repo, names):
    remote = dict(line.split(' ', 1) for line in git(repo, 'for-each-ref', '--format=%(refname) %(objectname)',
                                                     'refs/remotes/').splitlines())
    prefix = 'refs/remotes/origin/'
    if names is None and prefix + 'HEAD' in remote:
        default = git(repo, 'symbolic-ref', prefix + 'HEAD').removeprefix(prefix)
        names = default, default
    protected = {f'refs/heads/{name}' for name in ('main', 'master', *(names or ()))}
    base = prefix + names[1] if names else ''
    return protected, (base, remote[base]) if base in remote else None


def ancestor(repo, tip, base):
    result = subprocess.run(['git', '-C', repo, 'merge-base', '--is-ancestor', tip, base], capture_output=True)
    if result.returncode not in (0, 1):
        result.check_returncode()
    return result.returncode == 0


def on_remote(repo, tip):
    return bool(git(repo, 'for-each-ref', '--count=1', '--contains=' + tip, '--exclude=refs/remotes/*/HEAD',
                    '--format=%(refname)', 'refs/remotes/'))


def recorded_paths(*repos):
    """Index every naming loop, including those that have reached end."""
    paths = {}
    for repo in sorted(set(repos)):
        try:
            folders = list((repo / 'builds').iterdir())
        except FileNotFoundError:
            continue
        for folder in sorted(folders):
            if not folder.is_dir():
                continue
            loop = folder / 'loop.md'
            try:
                text = loop.read_text()
            except FileNotFoundError:
                continue
            raw = loop_record.fields(text).get('Worktree')
            if not raw:
                continue
            path = loop_record.worktree_path(raw)
            if path is None:
                continue
            try:
                ended = loop_record.current_stage(loop_record.parse_stage_log(text)) == 'end'
            except (ValueError, AttributeError, KeyError, TypeError):
                ended = False
            paths.setdefault(path, []).append(Loop(loop, not ended, repo))
    return paths


def record_checkouts(repo, supplied, move):
    checkouts = {repo, supplied}
    if move:
        config = (config_path() if shutil.which('docket') else
                  Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'docket/config.toml')
        if config.exists():
            repos = house_toml.loads(config.read_text()).get('repos', [])
            if not isinstance(repos, list) or not all(isinstance(entry, str) for entry in repos):
                raise ValueError('invalid docket repos')
            checkouts.update(Path(entry).expanduser().resolve() for entry in repos)
    return checkouts


def destination(repo, tree):
    return repo.with_name(repo.name + '-worktrees') / tree.path.name


def untracked_group(entry):
    parts = entry.rstrip('/').split('/')
    for depth, part in enumerate(parts[:-1]):
        if part == '__pycache__':
            return '**/__pycache__/'
        if part in ('.pi', 'node_modules'):
            return ('**/' if depth else '') + part + '/'
    return parts[0] + ('/' if len(parts) > 1 or entry.endswith('/') else '')


# Full matches against worktree-relative Git paths. Root-specific rules take precedence.
DISPOSABLE = (
    (re.compile(r'\.pi/.+', re.DOTALL), '.pi', 'Pi build runtime'),
    (re.compile(r'target/.+', re.DOTALL), 'target', 'docket Cargo build output'),
    (re.compile(r'(?:[^/]+/)*__pycache__/(?:[^/]+/)*[^/]+\.pyc'), None, 'regenerable Python bytecode'),
)


def docket_origin(repo):
    origin = git(repo, 'config', '--local', '--default', '', '--get', 'remote.origin.url')
    return bool(re.fullmatch(r'(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)'
                             r'rpmessner/docket(?:\.git)?/?', origin, re.IGNORECASE))


def untracked_entries(path, *options):
    return [entry for entry in git(path, 'ls-files', '-z', '--others', *options).split('\0') if entry]


def disposable_entries(path, entries, is_docket):
    @lru_cache(maxsize=None)
    def real_directory(parts):
        if not parts:
            return True
        directory = path.joinpath(*parts)
        return (real_directory(parts[:-1]) and stat.S_ISDIR(directory.lstat().st_mode)
                and not os.path.lexists(directory / '.git'))

    @lru_cache(maxsize=None)
    def disposable_root(root):
        if root == 'target':
            manifest = path / 'Cargo.toml'
            if not is_docket or not manifest.is_file() or manifest.is_symlink():
                return False
            ignored = subprocess.run(['git', '-C', path, 'check-ignore', '-q', 'target/'],
                                     capture_output=True)
            if ignored.returncode == 1:
                return False
            ignored.check_returncode()
        return not git(path, '--literal-pathspecs', 'ls-files', '-z', '--', root)

    for entry in entries:
        if entry.endswith('/'):
            return False  # Git lists an embedded repository as one opaque directory entry.
        for pattern, root, _ in DISPOSABLE:
            if pattern.fullmatch(entry):
                break
        else:
            return False
        parts = tuple(entry.split('/'))
        if (root and not disposable_root(root)) or (root is None and '.pi' in parts[:-1]):
            return False
        if not real_directory(parts[:-1]) or not stat.S_ISREG(path.joinpath(*parts).lstat().st_mode):
            return False
    return True


def discard_unignored_files(path, entries):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as tree:
        root = os.open(path, flags)
        tree.callback(os.close, root)
        for entry in entries:
            *parents, filename = entry.split('/')
            with ExitStack() as opened:
                parent = root
                for part in parents:
                    parent = os.open(part, flags, dir_fd=parent)
                    opened.callback(os.close, parent)
                if not stat.S_ISREG(os.stat(filename, dir_fd=parent, follow_symlinks=False).st_mode):
                    raise ValueError(f'disposable entry changed: {entry!a}')
                os.unlink(filename, dir_fd=parent)


def inspect(repo, tree, terminals, branches, records, migrate, move_records, *, inventory=False, is_docket=False):
    path = tree.path
    facts = set()
    loops = records.get(path, ())
    open_loop = any(loop.open for loop in loops)
    legacy = path.parent == repo.parent
    if path == repo:
        facts.add('main')
    if tree.locked:
        facts.add('locked')
    issue = idle_issue(path, terminals)
    if issue:
        facts.add('unknown terminals' if terminals is None else 'live')
    if within(Path.cwd(), path):
        facts.add('current')
    if not path.is_dir() or path.resolve() != path or tree.prunable:
        facts.add('unsafe path')
        if open_loop:
            facts.add('open record')
    if not tree.branch.startswith('refs/heads/'):
        facts.add('detached')
    protected, base = branches
    if tree.branch in protected:
        facts.add('protected')
    if facts:
        decision = decide(facts)
        if decision.reason == 'live Herdr terminal':
            return Decision('keep', issue)
        if (facts == {'unsafe path'} and tree.prunable and not os.path.lexists(path)
                and git(repo, 'rev-parse', '--verify', tree.branch) == tree.tip):
            return decide({'prunable' if on_remote(repo, tree.tip) else 'unpublished missing'})
        return decision
    if (git(path, 'rev-parse', '--show-toplevel') != str(path)
            or git(path, 'rev-parse', '--path-format=absolute', '--git-common-dir') != str(repo / '.git')):
        return decide({'unsafe path'})
    if any(item and not item.startswith('H ') for item in git(path, 'ls-files', '-vz').split('\0')):
        return decide({'index'})
    gitdir = Path(git(path, 'rev-parse', '--absolute-git-dir'))
    if any((gitdir / name).exists() for name in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD',
                                                 'rebase-apply', 'rebase-merge', 'sequencer', 'BISECT_START')):
        return decide({'operation'})
    # Keep ignored files too: unlike status, worktree remove can discard them.
    status = git(path, '--no-optional-locks', 'status', '--porcelain=v1', '-z', '-uno', '--ignore-submodules=none')
    if status:
        return decide({'changes'})
    entries = untracked_entries(path)
    groups = tuple(sorted(Counter(map(untracked_group, entries)).items())) if inventory else ()
    if not disposable_entries(path, entries, is_docket):
        return replace(decide({'untracked'}), untracked_groups=groups)
    if open_loop and not (move_records and legacy):
        return replace(decide({'open record'}), untracked_groups=groups)
    if not open_loop and base and ancestor(repo, tree.tip, base[1]):
        return replace(decide({'merged'}), untracked_groups=groups)
    if not on_remote(repo, tree.tip):
        facts.add('unpublished')
    if not base:
        facts.add('unknown base')
    if loops and not move_records:
        facts.add('recorded')
    if not legacy:
        facts.add('not legacy')
    target = destination(repo, tree)
    if target.parent.is_symlink() or (target.parent.exists() and not target.parent.is_dir()) or os.path.lexists(target):
        facts.add('destination')
    facts.add('migration' if migrate else 'no migration')
    return replace(decide(facts), untracked_groups=groups)


def write_record(record, text):
    record.seek(0)
    record.write(text)
    record.truncate()
    record.flush()


@dataclass(frozen=True)
class FileRewrite:
    source: Path
    target: Path
    original: bytes
    updated: bytes
    info: os.stat_result


def private_file(path):
    info = path.lstat()
    if path.resolve() != path or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f'unsafe migration file: {path}')
    return info


def brief_rewrite(loop, text, old, target):
    value = loop_record.fields(text).get('Brief')
    if not value:
        return None
    path = Path(value).expanduser()
    if path.parent != loop.parent:
        raise ValueError(f'unexpected brief path: {path}')
    info = private_file(path)
    original = path.read_bytes()
    spellings = [str(old)]
    home = Path.home()
    if old.is_relative_to(home):
        spellings.append(str(Path('~') / old.relative_to(home)))
    literal = '|'.join(re.escape(name) for name in spellings)
    pattern = r'(?<![\w./-])(?:' + literal + r')(?![\w-]|\.[\w.-])'
    updated = re.sub(pattern, lambda _: str(target), original.decode()).encode()
    if updated != original:
        return FileRewrite(path, path, original, updated, info)
    return None


def pi_rewrites(old, target):
    source, dest = loop_record.pi_session_dir(old), loop_record.pi_session_dir(target)
    sessions = {}
    for folder in (source, dest):
        if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
            raise ValueError(f'unsafe Pi session directory: {folder}')
    for path in sorted(source.glob('*.jsonl')):
        info = private_file(path)
        original = path.read_bytes()
        line, newline, rest = original.partition(b'\n')
        try:
            header = json.loads(line)
        except ValueError:
            continue  # launch.py ignores a file with no readable session header.
        if not (isinstance(header, dict) and header.get('type') == 'session'
                and isinstance(header.get('cwd'), str) and Path(header['cwd']).resolve() == old):
            continue  # Pi's encoding can map unrelated paths to the same directory.
        new_path = dest / path.name
        if os.path.lexists(new_path):
            raise ValueError(f'Pi session destination already exists: {new_path}')
        sessions[str(path)] = (path, new_path, header, original, newline + rest, info)
    for path, new_path, header, original, body, info in sessions.values():
        header['cwd'] = str(target)
        parent = header.get('parentSession')
        if isinstance(parent, str) and parent in sessions:
            header['parentSession'] = str(sessions[parent][1])
        yield FileRewrite(path, new_path, original, json.dumps(header).encode() + body, info)


def has_agy_conversation(tree):
    db = Path.home() / '.gemini' / 'antigravity-cli' / 'conversation_summaries.db'
    if not db.is_file():
        return False
    with closing(sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)) as conn:
        rows = conn.execute("SELECT workspace_uris FROM conversation_summaries WHERE parent_conversation_id = ''")
        for (value,) in rows:
            uris = json.loads(value) if value is not None else None
            if isinstance(uris, list) and tree.as_uri() in uris:
                return True
    return False


class MigrationRefused(ValueError):
    pass


def dependent_rewrites(loops, old, target, texts):
    if not loops:
        return ()
    if has_agy_conversation(old):
        raise MigrationRefused('stored Agy conversation')
    briefs = {}
    for loop, text in zip(loops, texts):
        edit = brief_rewrite(loop.path, text, old, target)
        if edit:
            briefs[edit.source] = edit
    return (*briefs.values(), *pi_rewrites(old, target))


def write_file(path, data, info, *, replace):
    # Publish complete contents without overwriting an existing Pi session.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as scratch:
        staged = Path(scratch.name)
        try:
            scratch.write(data)
            scratch.close()
            staged.chmod(stat.S_IMODE(info.st_mode))
            os.utime(staged, ns=(info.st_atime_ns, info.st_mtime_ns))
            if replace:
                staged.replace(path)
            else:
                os.link(staged, path)
        finally:
            staged.unlink(missing_ok=True)


def move_tree(repo, tree, target, loops, recheck):
    with ExitStack() as locks, ExitStack() as undo:
        edits = []
        for loop in loops:
            record = locks.enter_context(loop_record.lock_worktree_record(loop.path))
            text = record.read()
            edits.append((record, text, loop_record.worktree_rewrite(text, tree.path, target)))
        files = dependent_rewrites(loops, tree.path, target, (text for _, text, _ in edits))
        if not recheck():
            raise MigrationRefused('worktree safety checks changed during sweep')
        target.parent.mkdir(exist_ok=True)
        git(repo, 'worktree', 'move', tree.path, target)
        undo.callback(git, repo, 'worktree', 'move', target, tree.path)
        for edit in files:
            replace = edit.source == edit.target
            edit.target.parent.mkdir(exist_ok=True)
            write_file(edit.target, edit.updated, edit.info, replace=replace)
            if replace:
                undo.callback(write_file, edit.source, edit.original, edit.info, replace=True)
            else:
                undo.callback(edit.target.unlink)
                edit.source.unlink()
                undo.callback(write_file, edit.source, edit.original, edit.info, replace=False)
        for record, text, updated in edits:
            undo.callback(write_record, record, text)
            write_record(record, updated)
        undo.pop_all()


def delete_merged(repo, branch, tip, base):
    if not base or not ancestor(repo, tip, base[1]):
        return
    if any(tree.branch == branch for tree in worktrees(repo)):
        raise ValueError('branch still checked out')
    # Compare both the removed worktree tip and the remote base at deletion time.
    data = f'verify {base[0]} {base[1]}\ndelete {branch} {tip}\n'.encode()
    git(repo, 'update-ref', '--no-deref', '--stdin', input=data)


def error_text(exc):
    return os.fsdecode(exc.stderr).strip() if getattr(exc, 'stderr', None) else str(exc)


def sweep(repo, names, *, records_repo=None, apply=False, move=False):
    if not (repo / '.git').is_dir() or any(key in os.environ for key in
                                           ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_COMMON_DIR', 'GIT_INDEX_FILE')):
        raise ValueError('expected a main checkout without Git overrides')
    trees = worktrees(repo)
    if not trees or trees[0].path != repo:
        raise ValueError('expected the main checkout')
    branches = refs(repo, names)
    migrating = not apply or move
    records_root = records_repo or repo

    def read_records():
        return recorded_paths(*record_checkouts(repo, records_root, move))

    records = read_records()
    terminals = terminal_snapshot()
    is_docket = docket_origin(repo)

    def check(tree, snapshot, base_refs, paths):
        try:
            return inspect(repo, tree, snapshot, base_refs, paths, migrating, move,
                           inventory=not apply, is_docket=is_docket)
        except ERRORS as exc:
            return Decision('keep', f'cannot verify worktree: {error_text(exc)}')

    plan = [(tree, check(tree, terminals, branches, records)) for tree in trees]
    # Git's prune is repository-wide. Run it only if every prunable registration
    # is safe and the set is unchanged.
    prunable = {tree for tree in trees if tree.prunable}
    prune_plan = {tree for tree, decision in plan if decision.action == 'prune'}
    if prune_plan:
        if prune_plan != prunable:
            plan = [(tree, Decision('keep', 'global prune would touch a protected registration')
                     if decision.action == 'prune' else decision) for tree, decision in plan]
        elif apply:
            fresh = worktrees(repo)
            live = terminal_snapshot()
            records = read_records()
            if (prunable == {tree for tree in fresh if tree.prunable}
                    and all(check(tree, live, branches, records).action == 'prune' for tree in prune_plan)):
                git(repo, 'worktree', 'prune', '--expire=now')
            else:
                plan = [(tree, Decision('keep', 'prunable registrations changed during sweep')
                         if decision.action == 'prune' else decision) for tree, decision in plan]

    counts = Counter()
    for tree, decision in plan:
        action, reason = decision.action, decision.reason
        target = destination(repo, tree)
        loops = records.get(tree.path, ())
        files = ()
        if action == 'move' and loops and not apply:
            try:
                texts = [loop.path.read_text() for loop in loops]
                for text in texts:
                    loop_record.worktree_rewrite(text, tree.path, target)
                files = dependent_rewrites(loops, tree.path, target, texts)
            except ERRORS as exc:
                action, reason = 'keep', error_text(exc)
        if apply and action in ('remove', 'move'):
            branches = refs(repo, names)
            is_docket = docket_origin(repo)
            fresh = next((row for row in worktrees(repo) if row.path == tree.path), None)
            records = read_records()
            if fresh != tree or check(tree, terminal_snapshot(), branches, records) != decision:
                action, reason = 'keep', 'worktree safety checks changed during sweep'
            elif action == 'move':
                loops = records.get(tree.path, ())
                outside = next((loop.path for loop in loops if loop.checkout != records_root), None)

                def recheck():
                    latest = read_records()
                    return (latest.get(tree.path, ()) == loops and tree in worktrees(repo)
                            and check(tree, terminal_snapshot(), refs(repo, names), latest) == decision)

                if outside:
                    action, reason = 'keep', f'record outside the supplied checkout: {outside}'
                else:
                    try:
                        move_tree(repo, tree, target, loops, recheck)
                    except BlockingIOError:
                        action, reason = 'keep', 'loop record is locked'
                    except MigrationRefused as exc:
                        action, reason = 'keep', str(exc)
            else:
                try:
                    # Clear only approved non-ignored files; leave Git's non-forced removal checks in place.
                    unignored = untracked_entries(tree.path, '--exclude-standard')
                    if unignored:
                        if not disposable_entries(tree.path, unignored, is_docket):
                            raise ValueError('untracked files changed during sweep')
                        if any(row.startswith('160000 ') for row in git(tree.path, 'ls-files', '--stage', '-z').split('\0')):
                            raise ValueError('worktree contains a submodule')
                        discard_unignored_files(tree.path, unignored)
                        if check(tree, terminal_snapshot(), refs(repo, names), recorded_paths(repo, records_root)) != decision:
                            raise ValueError('worktree safety checks changed during sweep')
                    git(repo, 'worktree', 'remove', tree.path)
                except (OSError, ValueError) as exc:
                    action, reason = 'keep', f'cannot remove worktree: {error_text(exc)}'
                else:
                    delete_merged(repo, tree.branch, tree.tip, branches[1])
        action = 'remove' if action == 'prune' else action
        counts[action] += 1
        verb = 'kept' if action == 'keep' else f'{action}d' if apply else f'would {action}'
        suffix = f' -> {target}' if action == 'move' else ''
        print(f'{verb} {tree.path}{suffix}: {reason}')
        for group, count in decision.untracked_groups:
            print(f'  {group!a}: {count}')
        if action == 'move' and not apply:
            for loop in loops:
                suffix = ' (read-only checkout)' if loop.checkout != records_root else ''
                print(f'  would rewrite {loop.path}{suffix}')
            for edit in files:
                suffix = f' -> {edit.target}' if edit.source != edit.target else ''
                print(f'  would rewrite {edit.source}{suffix}')
    print(f'Summary: remove={counts["remove"]} move={counts["move"]} keep={counts["keep"]}')
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('--apply', action='store_true', help='execute removal; otherwise only preview')
    parser.add_argument('--move', action='store_true', help='also migrate eligible sibling worktrees with --apply')
    args = parser.parse_args()
    # Use the same branch and linked code checkout policy as dispatch.
    sync = runpy.run_path(str(Path(__file__).with_name('sync-main.py')))
    try:
        ticket_repo = args.repo.resolve(strict=True)
        has_docket = (ticket_repo / 'docket.toml').is_file()
        with ExitStack() as locks:
            if args.apply:
                with sync['in_checkout'](ticket_repo):
                    code, names = locks.enter_context(sync['locked_project'](expected=None if has_docket else (None, None)))
            else:
                code, names = sync['project'](ticket_repo) if has_docket else (None, None)
            sweep(code or ticket_repo, names, records_repo=ticket_repo, apply=args.apply, move=args.move)
    except (*ERRORS, sync['Refused']) as exc:
        parser.exit(1, f'worktree sweep: {error_text(exc)}\n')


if __name__ == '__main__':
    main()
