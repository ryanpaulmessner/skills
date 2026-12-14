#!/usr/bin/env python3
"""Publish a build, retire it after merge, or publish coordinator records.

Only a real, untracked .pi/ at the build root counts as runtime state.
Publish leaves it alone; retire deletes it just before removing the worktree.
"""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import tomllib

SCRIPTS = Path(__file__).resolve().parent
SYNC = runpy.run_path(str(SCRIPTS / 'sync-main.py'))
document = runpy.run_path(str(SCRIPTS / 'launch.py'))['document']
RUNTIME = '.pi'
FOOTER = '🤖 Generated with [Claude Code](https://claude.com/claude-code)'
TRAILER = 'Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>'


def step(plan, index, succeeded):
    if not succeeded:
        return 'refused' if index == 0 else 'failed', None
    index += 1
    return (index, plan[index]) if index < len(plan) else ('done', None)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def output(*args, cwd=None):
    return os.fsdecode(subprocess.check_output(args, cwd=cwd, stderr=subprocess.PIPE)).removesuffix('\n')


def git(cwd, *args):
    return output('git', *args, cwd=cwd)


def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def checkout(a):
    require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', a.ticket), 'invalid ticket')
    a.base, a.target = SYNC['default_branch']()
    config = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config') / 'docket/config.toml'
    repos = tomllib.loads(config.read_text())['repos'] if config.exists() else []
    require(isinstance(repos, list), 'invalid docket repos')
    a.configured = Path.cwd() in [Path(repo).expanduser().resolve() for repo in repos]


def safe_path(root, relative):
    path = root / relative
    require(path.resolve() == path and not path.is_symlink(), f'unsafe path: {path}')
    return path


def build(a):
    checkout(a)
    path = document(a.ticket, 'loop')
    try:
        loop = path.read_text()
    except FileNotFoundError as exc:
        raise ValueError(f'no build recorded for {a.ticket}: nothing to publish or retire') from exc
    fields = dict(re.findall(r'^- ([\w ]+): (.+)$', loop, re.M))
    if 'Tickets' not in fields and 'Ticket' in fields:
        fields['Tickets'] = fields['Ticket']
    coordinator = fields.get('Author') == 'coordinator'
    required = ('Tickets', 'Build name', 'Worktree', 'Branch')
    if coordinator:
        require('Terminal' not in fields, 'coordinator record cannot have a terminal')
    else:
        required += ('Terminal', 'Report')
    for key in required:
        require(fields.get(key, '').strip(), f'missing {key} in loop.md')
    a.tickets = fields['Tickets'].split()
    require(a.tickets[0] == a.ticket, 'wrong ticket in loop.md')
    require(all(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', t) for t in a.tickets), 'invalid ticket in loop.md')
    a.name = fields['Build name']
    a.terminal = None if coordinator else fields['Terminal'].split()[0]
    require((coordinator or re.fullmatch(r't[0-9a-z]+', a.terminal)) and re.fullmatch(r'[\w][\w.-]*', a.name),
            'invalid terminal or build name')
    a.tree = Path(fields['Worktree'])
    require(a.tree.is_absolute() and a.tree.resolve() == a.tree and a.tree != Path.cwd(),
            'invalid build worktree, not the default checkout')
    a.branch = fields['Branch']
    require(a.branch not in ('main', 'master', a.base), 'never operate on a default branch')
    require(not a.branch.startswith('-'), 'invalid branch')
    git('.', 'check-ref-format', 'refs/heads/' + a.branch)
    a.pr = document(a.ticket, 'pr').relative_to(Path.cwd())
    if not coordinator:
        report = Path(fields['Report'])
        require(report.parent == path.parent and report.resolve() == report
                and re.fullmatch(r'report(?:-r(?:[2-9]|[1-9][0-9]+))?\.md', report.name),
                'unexpected report path')
        a.report = report.relative_to(Path.cwd())


def clean(a):
    tree = a.tree
    require((tree/'.git').is_file() and git(tree, 'rev-parse', '--show-toplevel') == str(tree)
            and Path(git(tree, 'rev-parse', '--path-format=absolute', '--git-common-dir')) == Path.cwd()/'.git'
            and git(tree, 'branch', '--show-current') == a.branch, 'wrong worktree or branch')
    require(not Path(git(tree, 'rev-parse', '--absolute-git-dir'), 'MERGE_HEAD').exists(),
            'merge in progress')
    # Git status can hide local edits that worktree remove would discard.
    entries = git(tree, 'ls-files', '-vz').split('\0')
    require(all(not item or item.startswith('H ') for item in entries),
            'cannot verify worktree with hidden or unmerged index entries')
    runtime = tree / RUNTIME
    allow = (runtime.is_dir() and not runtime.is_symlink()
             and not git(tree, 'ls-files', '-z', '--', RUNTIME))
    changes = git(tree, 'status', '--porcelain=v1', '-z', '-uall', '--ignore-submodules=none')
    for item in changes.split('\0'):
        require(not item or (allow and item.startswith(f'?? {RUNTIME}/')), f'dirty worktree: {item}')
    return allow


def check_publish(a):
    require(a.gate and all(g.strip() for g in a.gate), 'provide at least one --gate')
    build(a)
    clean(a)
    require(git('.', 'rev-parse', 'HEAD') == a.target, 'sync main with origin first')
    a.deletions = set()
    a.files = [a.report] if a.terminal else []
    a.files.append(a.pr)
    for file in a.files:
        require(safe_path(Path.cwd(), file).is_file(), f'missing {file}')
        safe_path(a.tree, file)
    body = a.pr.read_text().rstrip().splitlines()
    require([line for line in body if line in ('## Summary', '## Evidence', '## Merge Danger')]
            == ['## Summary', '## Evidence', '## Merge Danger'] and body[-1] == FOOTER,
            'pr.md needs Summary, Evidence, Merge Danger and final attribution')


def merge(a):
    subject = f'chore({a.ticket}): merge {a.base} into {a.branch}'
    run('git', 'merge', '--no-ff', '-m', subject, a.target, cwd=a.tree)
    clean(a)


def commit_files(a, subject):
    for file in a.files:
        src = safe_path(Path.cwd(), file)
        dest = safe_path(a.tree, file)
        if file in a.deletions:
            dest.unlink()
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    run('git', '--literal-pathspecs', 'add', '--', *a.files, cwd=a.tree)
    if git(a.tree, 'diff', '--cached', '--name-only', '-z'):
        run('git', 'commit', '-m', subject, '-m', TRAILER, cwd=a.tree)
    a.head = git(a.tree, 'rev-parse', 'HEAD')


def documents(a):
    a.body = safe_path(a.tree, a.pr)
    # Keep the edit pending across a failed gate, push or gh call, not across
    # successful publishes (a later GitHub-only edit belongs to its author).
    a.pending = Path(git(a.tree, 'rev-parse', '--absolute-git-dir')) / 'closeout-body-pending'
    if not a.body.exists() or a.body.read_bytes() != a.pr.read_bytes():
        a.pending.touch()
    commit_files(a, f'docs({a.ticket}): publish change documents')


def gates(a):
    for command in a.gate:
        run('sh', '-ec', command, cwd=a.tree)


def push(a):
    clean(a)
    require(git(a.tree, 'rev-parse', 'HEAD') == a.head, 'commit changed before push')
    run('git', 'push', '-u', 'origin', f'{a.branch}:{a.branch}', cwd=a.tree)


def pull_request(a):
    prs = json.loads(output('gh', 'pr', 'list', '--head', a.branch, '--state', 'open',
                            '--json', 'url,baseRefName'))
    require(isinstance(prs, list) and len(prs) <= 1, 'ambiguous pull requests')
    if prs:
        require(prs[0]['baseRefName'] == a.base, 'existing PR targets a different base')
        url = prs[0]['url']
        if a.command == 'publish' and a.pending.exists():
            run('gh', 'pr', 'edit', url, '--body-file', a.body)
    else:
        url = output('gh', 'pr', 'create', '--base', a.base, '--head', a.branch,
                     '--title', a.title, '--body-file', a.body)
    if a.command == 'publish':
        a.pending.unlink(missing_ok=True)
    a.url = url


def owner_line(a):
    print(a.url)
    where = 'Review in docket’s Pull requests screen' if a.configured else (
        'Outside docket config; please approve in chat or add the repo to docket')
    print(f'{where}: {a.url}')


def terminals(a):
    rows = json.loads(output('hc', 'ls', '--all', '--json'))['terminals']
    require(isinstance(rows, list), 'invalid hc listing')
    by_id = {row['address']: row for row in rows}
    require(len(by_id) == len(rows), 'ambiguous terminal listing')
    parent = by_id.get(a.terminal)
    if parent:
        info = json.loads(output('hc', 'get', a.terminal))
        require(info['address'] == a.terminal and info.get('name') == a.name
                and Path(info['cwd']).resolve() == a.tree and info.get('labels', {}).get('ticket') == a.ticket
                and info['state'] in ('live', 'finished'), f'cannot verify ownership of {a.terminal}')
        parent = info
    children = [row for row in rows if row.get('parent') == a.terminal]
    require(parent or not children, 'cannot verify orphaned children')
    for child in children:
        require(child['state'] == 'finished', f'live child {child["address"]}')
    targets = children + ([parent] if parent else [])
    known = {row['address'] for row in targets}
    scratch = json.loads(output('hc', 'ls', '--all', '--label', f'ticket={a.ticket}',
                                '--label', 'scratch=1', '--json'))['terminals']
    require(isinstance(scratch, list), 'invalid scratch listing')
    for row in scratch:
        address = row['address']
        if address in known:
            continue
        info = json.loads(output('hc', 'get', address))
        require(info['address'] == address, f'cannot verify ownership of {address}')
        labels = info.get('labels', {})
        if labels.get('ticket') != a.ticket or labels.get('scratch') != '1':
            continue
        require(info['state'] == 'finished', f'live scratch terminal {address}')
        targets.append(info)
        known.add(address)
    return targets


def require_approval(a, url):
    if not a.configured:
        require(a.approved_in_chat, f'outside docket config: need --approved-in-chat for {url}')
        return
    questions = json.loads(output('docket', 'question', 'ls', '--json'))
    matching = [q for q in questions if q.get('pull') == url]
    need = f'need an answered accept for {url}'
    if not matching and any(q.get('pull') and q.get('answer') == 'accept' for q in questions):
        raise ValueError(f'no answer for this PR (accept for wrong URL); {need}')
    require(matching, f'no answer; {need}')
    require(len(matching) == 1 and matching[0].get('kind') == 'confirm', need)
    question = matching[0]
    require(question.get('status') == 'answered', f'no answer; {need}')
    require(question.get('answer') == 'accept', f'declined; {need}')


def approved(a):
    build(a)
    prs = json.loads(output('gh', 'pr', 'list', '--head', a.branch, '--state', 'all',
                            '--json', 'state,url,headRefName,baseRefName'))
    branch = [pr for pr in prs if pr['headRefName'] == a.branch]
    candidates = [pr for pr in branch if pr['state'] == 'OPEN']
    if not candidates:
        candidates = [pr for pr in branch if pr['state'] == 'MERGED']
    require(candidates, f'no pull request open or merged for {a.branch}')
    require(len(candidates) == 1, 'ambiguous pull requests')
    pr = candidates[0]
    require(pr['baseRefName'] == a.base, 'PR targets a different base')
    url = pr['url']
    number = re.search(r'/pull/([1-9][0-9]*)\Z', url)
    require(number, 'invalid pull request URL')
    if pr['state'] == 'MERGED':
        print(f'already merged {url}')
        return
    require_approval(a, url)
    print(f'approved {url}')
    print(f'gh pr merge {number[1]} --merge')


def check_retire(a):
    build(a)
    require((a.close or a.keep or '').strip(), 'supply a reason')
    pr = json.loads(output('gh', 'pr', 'view', a.branch, '--json', 'state,url,headRefName,baseRefName'))
    require(pr['state'] == 'MERGED' and pr['headRefName'] == a.branch and pr['baseRefName'] == a.base
            and pr['url'], f'need a MERGED pull request for {a.branch} into {a.base}')
    require_approval(a, pr['url'])
    if os.path.lexists(a.tree):
        clean(a)
    if a.terminal:
        terminals(a)


def sync_main(a):
    run(sys.executable, SCRIPTS/'sync-main.py', Path.cwd())


def verify_merged(a):
    # branch -d by itself may only check the feature's upstream, not main.
    if git('.', 'branch', '--list', a.branch):
        tip = git('.', 'rev-parse', 'refs/heads/' + a.branch)
        require(git('.', 'merge-base', tip, 'HEAD') == tip, f'{a.branch} tip not merged into {a.base}')


def ticket(a):
    for target in [a.ticket] if a.only_primary else a.tickets:
        status = json.loads(output('docket', 'show', target, '--json'))['status']
        if a.close:
            if status != 'closed':
                run('docket', 'close', target, '--reason', a.close)
        else:
            if status != 'open':
                run('docket', 'update', target, '--status', 'open')
            holds = json.loads(output('docket', 'hold', '--list', '--json'))
            if holds.get(target, {}).get('reason') != a.keep:
                run('docket', 'hold', target, '--reason', a.keep)
    run('docket', 'check')


def build_previews(a):
    run(sys.executable, SCRIPTS/'preview-cleanup.py', a.name)


def try_it_previews(a):
    run(sys.executable, SCRIPTS/'preview-cleanup.py', 'try-it-' + a.ticket)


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


def remove_tree(a):
    if os.path.lexists(a.tree):
        if clean(a):
            shutil.rmtree(a.tree/RUNTIME)
        run('git', 'worktree', 'remove', a.tree)


def remove_branch(a):
    if git('.', 'branch', '--list', a.branch):
        verify_merged(a)
        run('git', 'branch', '-d', a.branch)


FOLDERS = SYNC['FOLDERS']


def check_records(a):
    checkout(a)
    require(git('.', 'rev-parse', 'HEAD') == a.target, 'sync main with origin first')
    a.branch = f'chore/{a.ticket}-records'
    tracked = git('.', 'diff', '--no-renames', '--name-only', '-z', 'HEAD', '--', *FOLDERS)
    new = git('.', 'ls-files', '--others', '--exclude-standard', '-z', '--', *FOLDERS)
    a.files = sorted({Path(name) for name in (tracked + new).split('\0') if SYNC['managed'](Path(name))})
    require(a.files, 'nothing to publish')
    require(not git('.', 'branch', '--list', a.branch), f'inspect existing branch {a.branch}')
    require(not git('.', 'ls-files', '--unmerged', '-z', '--', *FOLDERS), 'unmerged records')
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
    counts = '\n'.join(f'- {folder}: {sum(f.parts[0] == folder for f in a.files)}' for folder in FOLDERS)
    closed = []
    for file in a.files:
        if file.parent == Path('tickets') and file.suffix == '.md' and file not in a.deletions:
            header = (a.tree/file).read_text().split('\n---', 1)[0]
            if 'status: closed' in header.splitlines():
                closed.append(file.stem)
    a.body = Path(git(a.tree, 'rev-parse', '--absolute-git-dir')) / 'records-pr.md'
    a.body.write_text(f'''## Summary

{counts}

Closed tickets: {', '.join(closed) or 'none'}.

## Evidence

- **Before:** {len(a.files)} local record changes on `{a.base}`.
- **After:** verified the same paths in `{a.head}`. No runtime changes to try.

## Merge Danger

**Door:** two-way

**Blast Radius:** records

{FOOTER}
''')


# Each plan starts with a read-only guard. Later failures leave work for a retry.
PLANS = {
    'approved': (approved,),
    'publish': (check_publish, merge, documents, gates, push, pull_request),
    'records': (check_records, records_tree, records_commit, push, pull_request, remove_tree),
    'retire': (check_retire, sync_main, verify_merged, ticket, build_previews, try_it_previews,
               remove_terminals, remove_tree, remove_branch),
}


TARGETS = {
    merge: 'base', sync_main: 'base', verify_merged: 'branch', gates: 'branch', push: 'branch',
    pull_request: 'branch', build_previews: 'name', remove_terminals: 'terminal',
    records_tree: 'tree', records_commit: 'branch', remove_tree: 'tree', remove_branch: 'branch',
}


def target(a, effect):
    if effect is ticket and not a.only_primary:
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
    publish.add_argument('--gate', action='append')
    retire = commands.add_parser('retire')
    for command in (commands.add_parser('approved'), retire):
        command.add_argument('ticket')
        command.add_argument('--approved-in-chat', action='store_true')
    reason = retire.add_mutually_exclusive_group(required=True)
    reason.add_argument('--close')
    reason.add_argument('--keep')
    retire.add_argument('--only-primary', action='store_true')
    records = commands.add_parser('records')
    records.add_argument('--ticket', required=True)
    records.add_argument('--title', required=True)
    a = parser.parse_args()
    plan = PLANS[a.command]
    index, effect = step(plan, -1, True)
    while effect:
        try:
            detail = effect(a)
            if effect is check_retire and not a.terminal:
                plan = tuple(f for f in plan if f is not remove_terminals)
            result = 'ok'
            if effect is remove_terminals and detail:
                result += ' removed ' + ' '.join(detail)
            if effect is ticket:
                result = 'closed' if a.close else 'open on hold'
            if effect is not approved:
                print(f'{effect.__name__} {target(a, effect)}: {result}', flush=True)
            if effect is pull_request:
                owner_line(a)
        except (ValueError, KeyError, TypeError, IndexError, OSError, subprocess.SubprocessError,
                SYNC['Refused']) as exc:
            state, _ = step(plan, index, False)
            print(f'{state} at {effect.__name__} {target(a, effect)}: {exc}', file=sys.stderr)
            if isinstance(exc, subprocess.CalledProcessError):
                for data in (exc.stdout, exc.stderr):
                    if data:
                        print(os.fsdecode(data).rstrip(), file=sys.stderr)
            for label, steps in [('completed', plan[:index]), ('remaining', plan[index:])]:
                print(label + ':', ', '.join(f.__name__ for f in steps) or 'none', file=sys.stderr)
            return 2 if state == 'refused' else 1
        index, effect = step(plan, index, True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
