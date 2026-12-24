#!/usr/bin/env python3
"""Publish a build, install or retire it after merge, or publish coordinator records.

Real, wholly untracked .pi/ directories at any depth count as runtime state.
Publish leaves them alone; retire deletes them just before removing the worktree.
"""
import argparse
from contextlib import ExitStack, contextmanager
import fcntl
from datetime import datetime, timezone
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

# python -I (as the Stop hook runs these) leaves the script's folder off the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ask
import branch_name
import instruct
import house_toml
import loop_record
import merge_queue
from docket_query import config_path, query, unique_keys
from github_origin import origin_repo

SCRIPTS = Path(__file__).resolve().parent
SYNC = runpy.run_path(str(SCRIPTS / 'sync-main.py'))
LAUNCH = runpy.run_path(str(SCRIPTS / 'launch.py'))
document = LAUNCH['document']
clean_runtime_dirs = LAUNCH['clean_runtime_dirs']
FOOTER = '🤖 Generated with [Claude Code](https://claude.com/claude-code)'
HEAD_WAIT_SECONDS = 30
HEAD_POLL_SECONDS = 2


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


def resolve_publish_target(checkout='.'):
    """Read docket branch --json in the ticket checkout; return None unless linked."""
    proc = subprocess.run(['docket', 'branch', '--json'], cwd=checkout, capture_output=True, text=True, timeout=30)
    if proc.returncode:
        if proc.returncode == 2 and proc.stderr.startswith("error: unknown command 'branch'."):
            return None
        raise ValueError(proc.stderr.strip() or proc.stdout.strip() or 'docket branch --json failed')
    try:
        data = json.loads(proc.stdout, object_pairs_hook=unique_keys)
    except ValueError as exc:
        raise ValueError('invalid docket branch --json') from exc
    require(isinstance(data, dict), 'invalid docket branch --json')
    if 'code_repo' not in data or data['code_repo'] is None:
        return None
    raw = data['code_repo']
    require(isinstance(raw, str) and raw.strip(), 'invalid code_repo in docket branch --json')
    code_repo = Path(raw)
    require(code_repo.is_absolute() and not code_repo.is_symlink() and code_repo.resolve() == code_repo
            and (code_repo / '.git').is_dir() and code_repo != Path(checkout).resolve()
            and git(code_repo, 'rev-parse', '--show-toplevel') == str(code_repo),
            f'invalid linked code_repo: {raw}')
    work = data.get('work_branch')
    default = data.get('default_branch')
    for key, name in (('work_branch', work), ('default_branch', default)):
        require(isinstance(name, str) and name.strip() and not name.startswith('-') and name != 'HEAD',
                f'invalid {key} in docket branch --json')
        try:
            git(code_repo, 'check-ref-format', 'refs/heads/' + name)
        except subprocess.CalledProcessError as exc:
            raise ValueError(f'invalid {key} in docket branch --json') from exc
    return dict(code_repo=code_repo, default_branch=default, work_branch=work)


def base_now(a):
    # The same tuple checkout_base returns, read again for a linked work branch.
    if a.linked:
        return a.default, a.base, linked_base(a.code_repo, a.base, fetch=False)[2]
    return SYNC['checkout_base']()


def linked_base(code_repo, work, *, fetch=True):
    head, _, _ = git(code_repo, 'ls-remote', '--symref', 'origin', 'HEAD').partition('\n')
    require(head.startswith('ref: refs/heads/'), 'cannot determine code repo origin default branch')
    code_default = head.split('/', 2)[2].split('\t')[0]
    ref = 'refs/heads/' + work
    refs = git(code_repo, 'ls-remote', '--heads', 'origin', ref).splitlines()
    target = next((row.split('\t')[0] for row in refs if row.endswith('\t' + ref)), None)
    require(target, f'missing origin/{work}')
    if fetch:
        run('git', 'fetch', '--no-tags', '--no-write-fetch-head', 'origin', target, cwd=code_repo)
        try:
            resolved = git(code_repo, 'rev-parse', '--verify', '--quiet', target + '^{commit}')
        except subprocess.CalledProcessError as exc:
            raise ValueError(f'origin/{work} moved during fetch; retry') from exc
        require(resolved == target, f'origin/{work} moved during fetch; retry')
    return code_default, work, target


def checkout(a):
    if a.ticket is not None:
        require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', a.ticket), 'invalid ticket')
    linked = resolve_publish_target() if a.command in ('publish', 'regate', 'approved', 'queue', 'retire') else None
    a.linked = linked is not None
    # Linked projects and projects with the setting keep every picture in the ticket checkout.
    a.local_pictures = a.linked or (a.command in ('publish', 'records', 'retire') and local_design_pictures())
    a.code_repo = linked['code_repo'] if linked else None
    a.git_repo = a.code_repo or Path.cwd()
    a.code_default = None
    if a.linked:
        require(a.command != 'regate', f'{a.command} is not supported for linked repos yet (sk-18v)')
        require(not any(os.environ.get(key) for key in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')),
                'explicit Git directory, worktree or index override')
        require(git('.', 'rev-parse', '--show-toplevel') == str(Path.cwd()) and Path('.git').is_dir(),
                'run at the root of the main checkout')
        a.local_records = True
        a.repo = origin_repo(a.code_repo)
        require(origin_repo(a.code_repo, push=True).lower() == a.repo.lower(),
                'origin push target differs from fetch')
        a.default = linked['default_branch']
        a.code_default, a.base, a.target = linked_base(a.code_repo, linked['work_branch'])
        a.separate = a.base != a.default
        a.protected = a.target
        a.repos = configured_repos()
        a.configured = Path.cwd() in a.repos
        return
    if a.command in ('publish', 'records'):
        a.local_records = closeout_config('HEAD').get('local_records', False)
        if a.command == 'records' and a.local_records:
            require(a.list, 'records are local in this checkout')
            print('records are local in this checkout')
    if a.command != 'retire' and not (a.command == 'records' and a.list):
        a.repo = origin_repo()
    if a.command == 'publish' or (a.command == 'records' and not a.list):
        require(origin_repo(push=True).lower() == a.repo.lower(), 'origin push target differs from fetch')
    a.default, a.base, a.target = SYNC['checkout_base'](dry_run=a.command == 'records' and a.list)
    a.separate = a.base != a.default
    a.protected = a.target if a.separate else 'HEAD'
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
    require(a.tree.is_absolute() and a.tree.resolve() == a.tree and a.tree != Path.cwd() and a.tree != a.git_repo,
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
    protected_branches = {'main', 'master', a.default, a.base}
    if a.code_default:
        protected_branches.add(a.code_default)
    require(a.branch not in protected_branches, 'never operate on a default branch or work branch')
    require(not a.branch.startswith(('-', '+', 'refs/')), 'invalid branch')
    git('.', 'check-ref-format', 'refs/heads/' + a.branch)
    a.pr = document(a.ticket, 'pr').relative_to(Path.cwd())
    if not coordinator or a.mockups:
        report = Path(fields['Report'])
        require(report.parent == path.parent and report.resolve() == report
                and re.fullmatch(r'report(?:-r(?:[2-9]|[1-9][0-9]+))?\.md', report.name),
                'unexpected report path')
        a.report = report.relative_to(Path.cwd())


def clean(a):
    return clean_tree(a.tree, a.branch, repo=a.git_repo)


def clean_tree(tree, branch, *, repo=None):
    require((tree/'.git').is_file() and git(tree, 'rev-parse', '--show-toplevel') == str(tree)
            and Path(git(tree, 'rev-parse', '--path-format=absolute', '--git-common-dir')) == (repo or Path.cwd())/'.git'
            and git(tree, 'branch', '--show-current') == branch, 'wrong worktree or branch')
    require(not Path(git(tree, 'rev-parse', '--absolute-git-dir'), 'MERGE_HEAD').exists(),
            'merge in progress')
    # Git status can hide local edits that worktree remove would discard.
    entries = git(tree, 'ls-files', '-vz').split('\0')
    require(all(not item or item.startswith('H ') for item in entries),
            'cannot verify worktree with hidden or unmerged index entries')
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
        if not a.linked:
            # Every commit counts: a push also uploads pictures that a later commit deletes.
            names = git(a.tree, 'log', '--format=', '--name-only', '--no-renames', '--diff-filter=d',
                        f'{a.target}..HEAD', '--', 'builds')
            committed = sorted({name for line in names.splitlines() if is_picture(name := line.strip('"'))})
            require(not committed, f'rebuild the branch without these committed pictures: {", ".join(committed)}')
        return None
    if not os.path.lexists(manifest):
        return None
    require('pr-assets' not in (a.default, a.base, a.branch), 'pr-assets must be a separate evidence branch')
    require(manifest.resolve() == manifest and manifest.is_file(), 'unsafe evidence manifest')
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
            data = path.read_bytes()
            require(data.startswith(b'\x89PNG\r\n\x1a\n'), f'not a PNG: {path}')
            files[dest] = SYNC['git']('hash-object', '-w', '--stdin', data=data).strip()

    pin = picture_commit(a.ticket, files)
    repo = a.repo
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


def picture_commit(ticket_id, files):
    # Build an orphan tree (or extend the remote tip) without checking out remote files.
    parent = git('.', 'ls-remote', 'origin', 'refs/heads/pr-assets').split('\t')[0]
    if parent:
        run('git', 'fetch', '--no-tags', '--no-write-fetch-head', 'origin', parent)
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp)/'index'))
        subprocess.run(['git', 'read-tree', parent or '--empty'], env=env, check=True, capture_output=True)
        entries = b''.join(b'100644 ' + blob + b'\t' + os.fsencode(name) + b'\0' for name, blob in files.items())
        subprocess.run(['git', 'update-index', '-z', '--index-info'], env=env, input=entries, check=True, capture_output=True)
        tree = subprocess.check_output(['git', 'write-tree'], env=env, text=True).strip()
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
    repo = a.repo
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
    captured = f'Captured: {a.target} {a.capture_head}'
    require([line for line in evidence if line.startswith('Captured:')] == [captured],
            f'recapture the final comparison and put "Captured: {a.target} {a.head}" in Evidence')


def lock_publish_tickets(a):
    for ticket_id in sorted(set(a.tickets)):
        path = safe_path(Path.cwd(), Path('.git') / f'dispatch-publish-{ticket_id}.lock')
        lock = a.locks.enter_context(path.open('a'))
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError(f'publish or regate already running for {ticket_id}') from error


def check_publish(a):
    build(a)
    if (a.linked or a.separate) and not branch_name.matches_branch_name(a.branch, a.tickets):
        existing = open_pull(a)
        if not (existing and branch_name.is_pull_recorded(existing)):
            branch_name.check_branch_name(a.branch, a.tickets)
    lock_publish_tickets(a)
    instruct.check_stops(a.tickets)
    require(a.gate and all(g.strip() for g in a.gate), 'provide at least one --gate')
    clean(a)
    a.deletions = set()
    a.files = [a.report] if a.terminal else []
    a.files.append(a.pr)
    for file in a.files:
        require(safe_path(Path.cwd(), file).is_file(), f'missing {file}')
        if not a.linked:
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
    a.pending = None if a.linked else Path(git(a.tree, 'rev-parse', '--absolute-git-dir')) / 'closeout-body-pending'
    if a.marked:
        # Commit the template; only the posted body names the resulting head.
        a.template = body
        a.head = a.capture_head = git(a.tree, 'rev-parse', 'HEAD')
        # Retry a failed gate, push or gh call only at the exact tip publish left.
        if a.pending and a.pending.exists():
            prior = a.pending.read_text().split()
            if (len(prior) == 3 and prior[:2] == [a.target, a.head]
                    and len(prior[2]) == len(a.head) and re.fullmatch('[0-9a-f]+', prior[2])
                    and f'Captured: {a.target} {prior[2]}' in body):
                a.capture_head = prior[2]
        check_captures(a, approvals)


def merge(a):
    if a.linked:
        return
    subject = f'chore({a.ticket}): merge {a.base} into {a.branch}'
    run('git', 'merge', '--no-ff', '-m', subject, a.target, cwd=a.tree)
    clean(a)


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
    failures = ['{file}: {reason}; {command}'.format(**error) for error in errors if error['file'] in copied]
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
    phase.enter_context(ask.git_lock())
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
            if a.local_pictures and is_picture(relative):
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
        a.files = []
        a.head = git(a.tree, 'rev-parse', 'HEAD')
    else:
        with ExitStack() as phase:
            closed = pending_tickets(a, phase)
            write_documents(a, closed)
    if a.marked and a.capture_head != a.head:
        check_capture_diff(a)


def write_documents(a, closed):
    a.files = build_records(a, closed)
    a.body = a.pr if a.marked else safe_path(a.tree, a.pr)
    # Keep the edit pending across a failed gate, push or gh call, not across
    # successful publishes (a later GitHub-only edit belongs to its author).
    if a.marked or a.pictures or not a.body.exists() or a.body.read_bytes() != SYNC['scrub'](a.pr.read_bytes()):
        a.pending.touch()
    with ExitStack() as rollback:
        commit_files(a, f'docs({a.ticket}): publish change documents', rollback)


def check_capture_diff(a):
    diff = subprocess.run(['git', 'diff', '--quiet', '--ignore-submodules=none', a.capture_head,
                           a.head, '--', '.', ':(exclude)builds',
                           *(f':(exclude,literal){p}' for p in a.files
                             if p.parent in (Path('tickets'), Path('docs/specs')))], cwd=a.tree)
    require(diff.returncode == 0,
            f'recapture the final comparison and put "Captured: {a.target} {a.head}" in Evidence')
    if a.pending:
        a.pending.write_text(f'{a.target} {a.head} {a.capture_head}\n')


def gate_log(a, command, error):
    folder = safe_path(Path.cwd(), a.pr.parent)
    n = 1
    while True:
        path = folder / f'gate-fail-{n}.log'
        try:
            log = path.open('xb')
            break
        except FileExistsError:
            n += 1
    with log:
        log.write(f'time: {datetime.now(timezone.utc).isoformat()}\ntip: {a.head}\n'
                  f'exit: {error.returncode}\ncommand: {command}\n'.encode())
        log.write(b'\nstdout:\n')
        log.write(error.stdout)
        log.write(b'\nstderr:\n')
        log.write(error.stderr)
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


def gates(a):
    record = safe_path(Path.cwd(), a.pr.parent/'gates.json')
    record.unlink(missing_ok=True)  # A failed rerun must not leave a green receipt.
    if a.linked:
        subject = f'chore({a.ticket}): merge {a.base} into {a.branch}'
        with trial_tree(a, a.head, a.target, subject, repo=a.code_repo) as (tree, commit):
            tree_id = git(tree, 'rev-parse', 'HEAD^{tree}')
            results = run_gates(a, tree, '', commit)
        save_record(record, dict(base=a.target, tip=a.head, tree=tree_id, gates=results))
        return
    results = run_gates(a, a.tree, a.branch, a.head)
    save_record(record, dict(base=a.target, tip=a.head, gates=results))


class GateFailure(ValueError):
    def __init__(self, path, error, summary):
        super().__init__(f'{error}\nlog: {path}\n{summary}')
        self.path = path


def run_gates(a, tree, branch, commit, *, commands=None):
    results = []
    for command in (a.gate if commands is None else commands):
        try:
            run('sh', '-ec', command, cwd=tree)
        except subprocess.CalledProcessError as error:
            path = gate_log(a, command, error)
            lines = os.fsdecode(error.stdout).splitlines() + os.fsdecode(error.stderr).splitlines()
            failures = [line for line in lines
                        if unittest_failure(line) or cargo_failure(line) or exunit_failure(line)]
            summary = '\n'.join(failures or lines[-20:])
            raise GateFailure(path, error, summary) from error
        results.append(dict(command=command, exit=0, time=datetime.now(timezone.utc).isoformat()))
        clean_tree(tree, branch, repo=a.git_repo)
        require(git(tree, 'rev-parse', 'HEAD') == commit, 'commit changed during gates')
    return results


def posted_body(a):
    """The body sent to GitHub: docket requires Captured to name the pull request's head.

    documents() proved nothing outside build records differs between the captured tip and that head.
    """
    body = SYNC['scrub']((a.picture_body if a.pictures else a.reviewed_body).encode()).decode()
    if not a.marked:
        return body
    return body.replace(f'Captured: {a.target} {a.capture_head}',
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
    # Serialize only submission. A gate, network wait or installer must not
    # prevent chat from saving a stop against the next operation.
    with ask.checkout_lock():
        instruct.check_stops(a.tickets)
        child = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    with child:
        stdout, stderr = child.communicate()
        if child.returncode:
            raise subprocess.CalledProcessError(child.returncode, args, stdout, stderr)
        return os.fsdecode(stdout).removesuffix('\n')


def pull_number(repo, url):
    pull = re.fullmatch(r'https://github\.com/([A-Za-z0-9_-]+/[A-Za-z0-9_.-]+)/pull/([1-9][0-9]*)', url)
    require(pull and int(pull[2]) < 2**64, 'invalid pull request URL')
    require(pull[1].lower() == repo.lower(), 'pull request does not match checkout origin')
    return pull[2]


def check_pull(a, pr):
    pull_number(a.repo, pr['url'])
    require(pr['isCrossRepository'] is False, 'need a same-repo PR')
    require(pr['headRefName'] == a.branch, 'wrong PR branch')
    require(pr['baseRefName'] == a.base, 'PR targets a different base' if not a.linked else
            f"target branch changed: PR targets {pr['baseRefName']}, linked work branch is {a.base}")


def live_pull(a, url, *, checks=False):
    number = pull_number(a.repo, url)
    fields = 'url,state,baseRefName,headRefName,headRefOid,isCrossRepository'
    if checks:
        fields += ',statusCheckRollup'
    view = json.loads(output('gh', 'pr', 'view', number, '--repo', a.repo, '--json', fields),
                      object_pairs_hook=unique_keys)
    require(view['url'] == url and view['isCrossRepository'] is False, 'wrong PR identity')
    require(view['state'] == 'OPEN' and view['baseRefName'] == a.base, 'need an open PR into ' + a.base)
    return view


def verify_target(a):
    require(origin_repo(a.git_repo).lower() == a.repo.lower(), 'checkout origin changed')
    target = output('gh', 'repo', 'view', a.repo, '--json', 'url', '--jq', '.url')
    require(target.lower() == f'https://github.com/{a.repo}'.lower(), 'gh target differs from checkout origin')


def open_pull(a):
    prs = json.loads(output('gh', 'pr', 'list', '--repo', a.repo, '--head', a.branch, '--state', 'open',
                            '--json', 'url,state,baseRefName,headRefName,headRefOid,isCrossRepository'),
                     object_pairs_hook=unique_keys)
    require(isinstance(prs, list) and len(prs) <= 1, 'ambiguous pull requests')
    if prs:
        check_pull(a, prs[0])
        require(prs[0]['state'] == 'OPEN', 'expected an open PR')
        a.previous_head = prs[0].get('headRefOid')
        return prs[0]['url']
    a.previous_head = None


def push(a):
    clean(a)
    require(git(a.tree, 'rev-parse', 'HEAD') == a.head, 'commit changed before push')
    if not a.linked:
        require(closeout_config('HEAD').get('local_records', False) == a.local_records,
                '.agents/closeout.toml records policy changed before push')
        if a.command == 'publish':
            require(local_design_pictures() == a.local_pictures, 'docket.toml picture setting changed before push')
    for directory in (a.git_repo, a.tree):
        require(origin_repo(directory).lower() == origin_repo(directory, push=True).lower() == a.repo.lower(),
                'origin changed before push')
    if a.linked:
        require(resolve_publish_target() == dict(code_repo=a.code_repo, default_branch=a.default, work_branch=a.base),
                'linked publish target changed before push')
        require(linked_base(a.code_repo, a.base, fetch=False) == (a.code_default, a.base, a.target),
                'base moved; sync and recapture')
    else:
        require(SYNC['checkout_base']() == (a.default, a.base, a.target), 'base moved; sync and recapture')
    if a.command == 'publish' and a.design:
        approvals = LAUNCH['check_approval'](a.design, a.tickets)
        if approvals:
            require(a.pr.read_text() == a.reviewed_body, 'pr.md changed; review again')
            check_captures(a, approvals)
            check_posted_body(a)
    # A push updates an existing PR even if we never edit its body.
    verify_target(a)
    a.existing = open_pull(a)
    if a.command == 'publish' and a.pictures:  # Always None where pictures stay local.
        pin, files = a.pictures
        submit(a, 'git', 'push', 'origin', f'{pin}:refs/heads/pr-assets')
        tip = assets_tip()
        for image in files:
            verify_picture(pin, tip, image)
    if a.linked:
        submit(a, 'git', 'push', 'origin', f'refs/heads/{a.branch}:refs/heads/{a.branch}', cwd=a.tree)
    else:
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
    if a.command == 'publish' and (a.linked or a.local_records or a.marked or a.pictures):
        # gh must post the bytes we checked even if the working copy changes during push.
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8') as snapshot:
            snapshot.write(posted_body(a))
            snapshot.flush()
            a.body = snapshot.name
            return post_pull_request(a)
    return post_pull_request(a)


def post_pull_request(a, *, sleep=time.sleep, monotonic=time.monotonic):
    if a.command == 'publish' and a.design:
        LAUNCH['check_approval'](a.design, a.tickets)
    url = a.existing
    if not url:
        url = submit(a, 'gh', 'pr', 'create', '--base', a.base, '--head', a.branch, '--repo', a.repo,
                     '--title', a.title, '--body-file', a.body)
    previous = getattr(a, 'previous_head', None) if a.existing else None
    view = live_pull(a, url)
    if previous is not None and previous != a.head:
        deadline = monotonic() + HEAD_WAIT_SECONDS
        while view['headRefName'] == a.branch and view['headRefOid'] == previous:
            remaining = deadline - monotonic()
            if remaining <= 0:
                break
            sleep(min(HEAD_POLL_SECONDS, remaining))
            view = live_pull(a, url)
    require(view['headRefName'] == a.branch and view['headRefOid'] == a.head, 'wrong PR head')
    if a.existing and a.command == 'publish' and (a.linked or a.local_records or (a.pending and a.pending.exists())):
        submit(a, 'gh', 'pr', 'edit', url, '--body-file', a.body, '--repo', a.repo)
    a.url = url
    if a.command == 'publish':
        if a.pending:
            a.pending.unlink(missing_ok=True)
        with ask.checkout_lock():
            holds = json.loads(output('docket', 'hold', '--list', '--json'))
            for target in a.tickets:
                if target not in holds:
                    run('docket', 'hold', target, '--reason', 'Review the pull request', '--waits-on', url)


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
                and Path(info['cwd']).resolve() == a.tree and info.get('labels', {}).get('ticket') == a.ticket
                and info.get('labels', {}).get('role') != 'issue-chat'
                and info['state'] in ('live', 'finished'), f'cannot verify ownership of {a.terminal}')
        parent = info
    children = [row for row in rows if row.get('parent') == a.terminal]
    if children:
        chats = json.loads(output('hc', 'ls', '--all', '--label', 'role=issue-chat', '--json'))['terminals']
        addresses = {row['address'] for row in chats}
        children = [row for row in children if row['address'] not in addresses]
    require(parent or not children, 'cannot verify orphaned children')
    for child in children:
        require(child['state'] == 'finished', f'live child {child["address"]}')
    return children + ([parent] if parent else [])


RECEIPT = {
    ('missing', 'use'): ('missing', 'request-gates'),
    ('fresh', 'use'): ('fresh', 'accept'),
    ('stale', 'use'): ('stale', 'refuse'),
    ('fresh', 'regate'): ('stale', 'mark'),
    ('stale', 'regate'): ('stale', 'keep'),
    ('missing', 'regate'): ('missing', 'keep'),
    ('stale', 'pass'): ('fresh', 'replace'),
    ('missing', 'pass'): ('fresh', 'replace'),
}


def receipt_step(state, event):
    return RECEIPT.get((state, event), ('invalid', 'refuse'))


def receipt_state(record):
    if record is None:
        return 'missing'
    return 'fresh' if record.get('stale', False) is False else 'stale'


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
    return record


def require_gates(a, listed_head):
    if a.linked:
        return linked_gates(a, listed_head)
    record = gate_record(a, listed_head)
    command = f'closeout.py regate {a.ticket}'
    _, effect = receipt_step(receipt_state(record), 'use')
    require(effect != 'request-gates', f"missing gates; run {command} --gate '<command>' for all checks")
    require(effect == 'accept', f'stale gates; run {command}')
    # GitHub's baseRefOid is the base at the last head push, not the branch tip.
    if a.command != 'queue':
        require(record.get('base') == a.target, f'base moved; run {command}')
    return [gate['command'] for gate in record['gates']]


def passing(check):
    if 'status' in check:
        return check['status'] == 'COMPLETED' and check.get('conclusion') in ('SUCCESS', 'NEUTRAL', 'SKIPPED')
    return check.get('state') == 'SUCCESS'


def require_tracked(url):
    target = query('pull', 'checkout', url)
    if target is None:
        require(Path.cwd() in configured_repos(), 'need a configured docket ticket repo; watch-only is not supported')
    else:
        require(target.get('reason') == 'tracked' and target.get('checkout') == str(Path.cwd()),
                'pull request does not match this tracked checkout')


def require_approval(a, url, *, listed_head=None):
    if a.linked:
        return linked_merge(a, url, listed_head=listed_head)
    number = pull_number(a.repo, url)
    require_tracked(url)
    verify_target(a)
    view = live_pull(a, url, checks=True)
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
    try:
        raw = subprocess.check_output(['docket', 'pull', 'show', url, '--json'], stderr=subprocess.PIPE, timeout=10)
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError) as exc:
        raise ValueError(f'approval lookup failed; {need}') from exc
    if (a.command == 'queue' and isinstance(record, dict) and record.get('approved') is False
            and record.get('reason') in ('missing', 'stale') and record.get('pull') == url):
        return None, None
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
    return f"gh pr merge {number} --merge --repo {a.repo} --match-head-commit {record['head']}", at


def gh_error(url, exc):
    detail = os.fsdecode(getattr(exc, 'stderr', None) or b'').strip() or str(exc)
    return ValueError(f'GitHub error reading {url}: {detail}')


def is_ancestor(repo, ancestor, descendant):
    proc = subprocess.run(['git', 'merge-base', '--is-ancestor', ancestor, descendant], cwd=repo,
                          capture_output=True)
    return proc.returncode == 0


def linked_gates(a, listed_head):
    # A linked gate run is valid only for this head, merged with the work branch as it is now.
    record = gate_record(a, listed_head)
    state = receipt_state(record)
    require(state != 'missing', f'no gate run for {listed_head}; run publish again, then approve')
    require(state == 'fresh', 'gate run is stale; run publish again, then approve')
    if a.command != 'queue':
        require(record.get('base') == a.target, 'work branch moved since the gate run; run publish again')
    return [gate['command'] for gate in record['gates']]


def linked_merge(a, url, *, listed_head=None):
    """Read every pre-merge fact for a linked pull request now.

    Returns the pinned merge command and approved_at, or raises a ValueError that names the refusal.
    """
    number = pull_number(a.repo, url)
    require(a.pull is None, 'linked approval needs a build with a gate run; --pull is not supported for linked repos')
    work = resolve_publish_target()
    require(work and work['code_repo'] == a.code_repo and work['work_branch'] == a.base,
            'linked work branch changed in docket branch --json; run again')
    require_tracked(url)
    verify_target(a)
    try:
        fields = 'url,state,baseRefName,headRefName,headRefOid,isCrossRepository,statusCheckRollup'
        view = json.loads(output('gh', 'pr', 'view', number, '--repo', a.repo, '--json', fields),
                          object_pairs_hook=unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise gh_error(url, exc) from exc
    require(isinstance(view, dict) and view.get('url') == url and view.get('isCrossRepository') is False,
            'wrong PR identity')
    require(view['state'] == 'OPEN', f'{url} is not open')
    require(view['baseRefName'] == a.base,
            f"target branch changed: {url} targets {view['baseRefName']}, linked work branch is {a.base}")
    require(view['headRefName'] == a.branch, 'wrong PR branch')
    head = view['headRefOid']
    require(re.fullmatch('[0-9a-f]{40}', str(head)) is not None, 'GitHub returned an invalid head')
    require(listed_head in (None, head), 'head changed since it was listed; review and publish again')

    need = f"{url}: owner must press Approve on docket's Pull requests tab for the current head"
    try:
        raw = subprocess.check_output(['docket', 'pull', 'show', url, '--json'], stderr=subprocess.PIPE, timeout=10)
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError) as exc:
        raise ValueError(f'approval lookup failed; {need}') from exc
    require(isinstance(record, dict) and record.get('version') == 1 and record.get('pull') == url,
            f'invalid docket verdict; {need}')
    if record.get('approved') is not True:
        reason = record.get('reason')
        if a.command == 'queue' and reason in ('missing', 'stale', 'unrecorded'):
            return None, None  # Queue skips unapproved pulls; approve or record them, then rerun.
        if reason == 'unrecorded':
            raise ValueError(f"{url} is not recorded in docket; record it on docket's Pull requests tab, then approve")
        raise ValueError(f'{url}: approval is {reason or "absent"}; {need}')
    require(record.get('reason') == 'owner_approved', f'invalid docket verdict; {need}')
    require(record.get('head') == head, f"new commit after approval: approved {record.get('head')}, PR head is {head}")
    at = record.get('approved_at')
    if a.command == 'queue' or at is not None:
        at = merge_queue.parse_approved_at(url, at)
    require_gates(a, head)
    checks = view.get('statusCheckRollup')
    require(isinstance(checks, list) and all(isinstance(c, dict) and passing(c) for c in checks),
            'PR checks missing, pending or failed')
    return f"gh pr merge {number} --merge --repo {a.repo} --match-head-commit {head}", at


def build_pull(a):
    prs = json.loads(output('gh', 'pr', 'list', '--repo', a.repo, '--head', a.branch, '--state', 'all',
                            '--json', 'state,url,headRefName,baseRefName,headRefOid,baseRefOid,isCrossRepository'))
    branch = [pr for pr in prs if pr['headRefName'] == a.branch]
    candidates = [pr for pr in branch if pr['state'] == 'OPEN']
    if not candidates:
        candidates = [pr for pr in branch if pr['state'] == 'MERGED']
    require(candidates, f'no pull request open or merged for {a.branch}')
    require(len(candidates) == 1, 'ambiguous pull requests')
    pr = candidates[0]
    check_pull(a, pr)
    return pr


def session_scope(*, coordinator=False):
    address = os.environ.get('HC_TERMINAL_ID')
    if not address:
        return None
    labels = LAUNCH['terminal_labels'](address)
    if coordinator:
        require(labels.get('role') == 'coordinator', 'hand-over requires a coordinator')
    return LAUNCH['initiative'](address, labels)


def repo_only():
    require(not session_scope(), 'initiative coordinators must run closeout.py hand-over <ticket>')


def approved(a):
    repo_only()
    if a.pull is not None:
        checkout(a)
        url = a.pull
        command, _ = require_approval(a, url)
    else:
        build(a)
        pr = build_pull(a)
        url = pr['url']
        if pr['state'] == 'MERGED':
            print(f'already merged {url}')
            return
        command, _ = require_approval(a, url, listed_head=pr['headRefOid'])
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
    scope = session_scope(coordinator=True)
    require(scope, 'hand-over requires an initiative coordinator')
    with ask.git_lock():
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


def verify_images(a):
    report = safe_path(Path.cwd(), a.report).read_text()
    local = resolve_publish_target() is not None or local_design_pictures()  # Same evidence source as publish.
    if not local:
        repo = origin_repo()
        pattern = (rf'Image: https://github.com/{re.escape(repo)}/blob/([0-9a-f]{{40}})/'
                   r'([\w.-]+)/([\w-][\w.-]*/[\w-][\w.-]*\.png)\?raw=true')
        tip = assets_tip()
    covered = set()
    for line in report.splitlines():
        if not line.strip().startswith('Image:'):
            require(not re.search(r'https?://\S+\.png\b', line, re.I), 'put every design image on an Image: URL line')
            continue
        if local:
            match = re.fullmatch(r'Image: (builds/([\w.-]+)/\S+)', line)
            require(match and match[2] in a.tickets and valid_local_picture(match[1]),
                    f'invalid design image: {line}')
            local_picture(match[1])
            covered.add(match[2])
            continue
        match = re.fullmatch(pattern, line)
        require(match and match[2] in a.tickets, f'invalid design image: {line}')
        pin, ticket_id, path = match.groups()
        verify_picture(pin, tip, f'{ticket_id}/{path}')
        covered.add(ticket_id)
    require(covered == set(a.tickets),
            'report needs Image: lines for every ticket (pr-assets URLs, or builds/TICKET/ paths where pictures stay local)')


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


def staging_request(text):
    match = re.search(r'^## Staging check[ \t]*$\n?(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not match:
        return None
    body = ' '.join(match[1].split())
    return None if body.lower().rstrip('.') in ('', 'none', 'n/a', 'not needed', 'no') else body


def file_staging_step(a):
    # Close-out never runs a staging check. It files an owner step when the ticket or pr.md asks for one.
    if not a.linked:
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
        require(candidate not in (a.base, a.default, a.code_default),
                'refusing to push work or default branch')
        local = git(a.code_repo, 'branch', '--list', candidate)
        remote = git(a.code_repo, 'ls-remote', '--heads', 'origin', 'refs/heads/' + candidate)
        if not local and not remote:
            return candidate
        number += 1


def decide_stacked_action(a, pr, lower_head):
    """Decide retarget, replace (cherry-pick), or stop for a stacked pull request."""
    head = pr['headRefOid']
    require(re.fullmatch('[0-9a-f]{40}', str(head)) is not None, 'GitHub returned an invalid head')
    run('git', 'fetch', '--no-tags', '--no-write-fetch-head', 'origin', head, cwd=a.code_repo)
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder).resolve() / 'check'
        try:
            with ask.git_lock():
                run('git', 'worktree', 'add', '--detach', tree, head, cwd=a.code_repo)
            try:
                run('git', 'merge', '--no-commit', '--no-ff', a.target, cwd=tree)
                run('git', 'merge', '--abort', cwd=tree)
                return dict(action='retarget', head=head)
            except subprocess.CalledProcessError:
                subprocess.run(['git', 'merge', '--abort'], cwd=tree, capture_output=True)
        finally:
            if not tree.is_symlink() and (tree / '.git').is_file():
                with ask.git_lock():
                    run('git', 'worktree', 'remove', '--force', tree, cwd=a.code_repo)
    if is_ancestor(a.code_repo, lower_head, head):
        raw_commits = git(a.code_repo, 'rev-list', '--reverse', f'{lower_head}..{head}')
    else:
        raw_commits = git(a.code_repo, 'rev-list', '--reverse', '--cherry-pick', '--right-only',
                          f'{a.target}...{head}')
    commits = [c for c in raw_commits.splitlines() if c.strip()]
    if not commits:
        return dict(action='stop', reason=f'no stacked commits to cherry-pick onto {a.base}')
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder).resolve() / 'cherry'
        try:
            with ask.git_lock():
                run('git', 'worktree', 'add', '--detach', tree, a.target, cwd=a.code_repo)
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
                with ask.git_lock():
                    run('git', 'worktree', 'remove', '--force', tree, cwd=a.code_repo)


def gate_stacked_retarget(item, head, target, commands, *, merged):
    if item is None or not commands:
        return False
    record = safe_path(Path.cwd(), item.pr.parent / 'gates.json')
    record.unlink(missing_ok=True)
    if merged:
        subject = f'chore({item.ticket}): merge {item.base} into {item.branch}'
        with trial_tree(item, head, target, subject, repo=item.code_repo) as (tree, commit):
            tree_id = git(tree, 'rev-parse', 'HEAD^{tree}')
            results = run_gates(item, tree, '', commit, commands=commands)
    else:
        with tempfile.TemporaryDirectory() as folder:
            tree = Path(folder).resolve() / 'trial'
            try:
                with ask.git_lock():
                    run('git', 'worktree', 'add', '--detach', tree, head, cwd=item.code_repo)
                tree_id = git(tree, 'rev-parse', 'HEAD^{tree}')
                results = run_gates(item, tree, '', head, commands=commands)
            finally:
                if not tree.is_symlink() and (tree / '.git').is_file():
                    with ask.git_lock():
                        run('git', 'worktree', 'remove', '--force', tree, cwd=item.code_repo)
    save_record(record, dict(base=target, tip=head, tree=tree_id, gates=results))
    return True


def retarget_stacked(a):
    fields = 'url,number,state,title,body,baseRefName,headRefName,headRefOid,isCrossRepository'
    pulls = json.loads(output('gh', 'pr', 'list', '--repo', a.repo, '--state', 'open',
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
        number = pull_number(a.repo, url)
        branch = pr['headRefName']
        decision = decide_stacked_action(a, pr, lower_head)
        action = decision['action']
        item = build_for_branch(a, branch)
        commands = stacked_gate_commands(item)
        if action == 'retarget':
            head = decision['head']
            run('gh', 'pr', 'edit', number, '--repo', a.repo, '--base', a.base)
            gate_stacked_retarget(item, head, a.target, commands, merged=True)
            print(f'retargeted {url} to {a.base}; approval does not carry over, owner must approve head {head}',
                  flush=True)
        elif action == 'replace':
            new_head = decision['head']
            new_branch = fresh_rebased_branch(a, branch)
            require(new_branch not in (a.base, a.default, a.code_default),
                    'refusing to push work or default branch')
            run('git', 'push', 'origin', f'{new_head}:refs/heads/{new_branch}', cwd=a.code_repo)
            title = pr.get('title') or f'Replace {branch}'
            note = (f'Replaces {url} after {a.branch} merged into {a.base}.\n'
                    f'No approval carried over from {url}; owner must approve this head.\n')
            body_text = (pr.get('body') or '').rstrip()
            combined_body = f'{body_text}\n\n{note}' if body_text else note
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8') as body_file:
                body_file.write(combined_body)
                body_file.flush()
                replacement_url = output('gh', 'pr', 'create', '--base', a.base, '--head', new_branch,
                                         '--repo', a.repo, '--title', title, '--body-file', body_file.name)
            gate_stacked_retarget(item, new_head, a.target, commands, merged=False)
            run('gh', 'pr', 'close', number, '--repo', a.repo, '--comment',
                f'Replaced by {replacement_url} after {a.branch} merged into {a.base}. No approval carried over.')
            print(f'replaced {url} with {replacement_url} ({new_branch}); no approval carried over',
                  flush=True)
        else:
            reason = decision['reason']
            run('gh', 'pr', 'close', number, '--repo', a.repo, '--comment',
                f'Cannot retarget onto {a.base} after {a.branch} merged: {reason}')
            raise ValueError(f'stacked PR {url} conflicts with {a.base} and could not be cherry-picked: {reason}')


def linked_merged_pull(a):
    fields = 'state,url,headRefName,headRefOid,baseRefName,mergeCommit,isCrossRepository'
    try:
        pr = json.loads(output('gh', 'pr', 'view', a.branch, '--repo', a.repo, '--json', fields),
                        object_pairs_hook=unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise gh_error(a.branch, exc) from exc
    pull_number(a.repo, pr['url'])
    require(pr.get('isCrossRepository') is False, 'need a same-repo PR')
    require(pr.get('state') == 'MERGED' and pr.get('headRefName') == a.branch,
            f'need a MERGED pull request for {a.branch}')
    require(pr.get('baseRefName') == a.base,
            f"target branch changed: {a.branch} merged into {pr.get('baseRefName')}, linked work branch is {a.base}")
    merge = (pr.get('mergeCommit') or {}).get('oid')
    head = pr.get('headRefOid')
    require(merge and head, 'GitHub did not report the merge commit')
    require(is_ancestor(a.git_repo, merge, a.target), f'merge commit is not on origin/{a.base}')
    require(is_ancestor(a.git_repo, head, merge), f'merged head is not in the merge commit for {a.branch}')
    return pr


def check_retire(a):
    build(a)
    require(a.design_round == a.mockups and (not a.discard_design_branch or a.mockups),
            'use --design-round only and always for a design round')
    require(a.mockups or (a.close or a.keep or '').strip(), 'supply a reason')
    require(not a.linked or (a.close and not a.mockups), 'linked retire runs after a merge: use --close')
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
    a.unchanged = not a.linked and (bool(a.base_sha) and bool(git('.', 'branch', '--list', a.branch))
                                    and git('.', 'rev-parse', 'refs/heads/' + a.branch) == a.base_sha)
    if a.mockups:
        require(not a.only_primary and a.branch != 'pr-assets', 'retire the entire prototype branch only')
        a.tip = git('.', 'rev-parse', 'refs/heads/' + a.branch)
        if a.retiring_tip:
            require(a.tip == a.retiring_tip, 'design branch changed since retirement began')
        else:
            require(a.tree.exists(), 'cannot identify prototype branch without its worktree')
        check_round_history(a)
        if not a.discard_design_branch:
            verify_images(a)
    elif not a.unchanged:
        a.merged_pr = linked_merged_pull(a) if a.linked else merged_pull(a)
        a.merged_url = a.merged_pr['url']
    if os.path.lexists(a.tree):
        clean(a)
    if a.terminal:
        terminals(a)


def merged_pull(a):
    repo = origin_repo()
    pr = json.loads(output('gh', 'pr', 'view', a.branch, '--repo', repo, '--json',
                           'state,url,headRefName,headRefOid,baseRefName,mergeCommit,isCrossRepository'))
    pull_number(repo, pr['url'])
    require(pr['isCrossRepository'] is False, 'need a same-repo PR')
    require(pr['state'] == 'MERGED' and pr['headRefName'] == a.branch and pr['baseRefName'] == a.base
            and pr['url'], f'need a MERGED pull request for {a.branch} into {a.base}')
    return pr


def sync_main(a):
    if not a.separate:  # checkout_base already fetched and pinned the work tip.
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
    parents = set()
    targets = [a.ticket] if a.only_primary else a.tickets
    if not a.mockups and not a.unchanged:
        # Only after verify_merged, before an owner ask checks for competing pulls.
        with ask.checkout_lock():
            for target in targets:
                holds = json.loads(output('docket', 'hold', '--list', '--json'))
                if holds.get(target, {}).get('waits_on') == a.merged_url:
                    run('docket', 'release', target)
    if a.step or a.question:
        # Check every target before changing any ticket.
        for target in targets:
            owner_ask(a, target, preflight=True)
        a.ask_ids = []
    for target in targets:
        current = json.loads(output('docket', 'show', target, '--json'))
        status = current['status']
        if a.mockups:
            require(status in ('in_progress', 'open'), f'unexpected status for {target}: {status}')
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
            else:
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


def remove_tree(a):
    if os.path.lexists(a.tree):
        for runtime in clean(a):
            shutil.rmtree(runtime)
        if getattr(a, 'mockups', False) and not a.retiring_tip:
            # A retry after removing the tree must never adopt a different branch tip.
            with document(a.ticket, 'loop').open('a') as loop:
                LAUNCH['note'](loop, 'Retiring design tip', a.tip)
        run('git', 'worktree', 'remove', a.tree, cwd=a.git_repo)


def remove_linked_branch(a):
    # The work is merged into the linked work branch; delete only the tip that was checked.
    if git(a.git_repo, 'branch', '--list', a.branch):
        ref = 'refs/heads/' + a.branch
        tip = git(a.git_repo, 'rev-parse', ref)
        require(is_ancestor(a.git_repo, tip, a.target), f'{a.branch} tip not merged into {a.base}')
        require('branch ' + ref not in git(a.git_repo, 'worktree', 'list', '--porcelain').splitlines(),
                'branch still checked out')
        run('git', 'update-ref', '--no-deref', '-d', ref, tip, cwd=a.git_repo)


def remove_branch(a):
    if a.linked:
        return remove_linked_branch(a)
    if git('.', 'branch', '--list', a.branch):
        local_tip = getattr(a, 'local_merge_tip', None)
        if a.mockups or a.separate or local_tip:
            # branch -d checks the default checkout or upstream, neither of which
            # contains a local-only merge. Delete only the tip verified above.
            if local_tip:
                tip = local_tip
            elif a.mockups:
                tip = a.tip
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
            pr = json.loads(output('gh', 'pr', 'view', branch, '--repo', a.repo, '--json',
                                   'url,state,headRefName,baseRefName,isCrossRepository'))
            pull_number(a.repo, pr['url'])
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
        submit(a, 'sh', '-ec', a.install)
    except subprocess.CalledProcessError as error:
        log = gate_log(a, a.install, error)
        save_record(a.result, dict(result, exit=error.returncode, log=log.name))
        raise ValueError(f'{error}\nlog: {log}') from error
    save_record(a.result, dict(result, exit=0))


def check_regate(a):
    build(a)
    lock_publish_tickets(a)
    pr = build_pull(a)
    require(pr['state'] == 'OPEN' and pr['isCrossRepository'] is False, 'need an open same-repo PR')
    a.head = pr['headRefOid']
    require(re.fullmatch('[0-9a-f]{40}', a.head) and
            git('.', 'rev-parse', 'refs/remotes/origin/' + a.branch) == a.head,
            'PR head differs from origin; review and publish again')
    a.receipt = gate_record(a, a.head)
    if not a.gate and a.receipt:
        a.gate = [g['command'] for g in a.receipt['gates']]
    require(a.gate and all(g.strip() for g in a.gate), 'provide --gate for every repo and ticket check')


@contextmanager
def trial_tree(a, start, revision, subject, *, repo='.'):
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder).resolve()/'trial'
        try:
            with ask.git_lock():
                run('git', 'worktree', 'add', '--detach', tree, start, cwd=repo)
            try:
                run('git', 'merge', '--no-ff', '-m', subject, revision, cwd=tree)
            except subprocess.CalledProcessError as error:
                conflicts = [f for f in git(tree, 'diff', '-z', '--name-only', '--diff-filter=U').split('\0') if f]
                path = gate_log(a, f'git merge {revision} into {start}', error)
                summary = (f'merge conflict with {a.base}: {", ".join(conflicts)}'
                           if conflicts else 'trial merge failed')
                raise GateFailure(path, error, summary) from error
            yield tree, git(tree, 'rev-parse', 'HEAD')
        finally:
            # A failing post-checkout hook can leave the worktree registered.
            if not tree.is_symlink() and (tree/'.git').is_file():
                with ask.git_lock():
                    run('git', 'worktree', 'remove', '--force', tree, cwd=repo)


def regate(a):
    path = safe_path(Path.cwd(), a.pr.parent/'gates.json')
    state, effect = receipt_step(receipt_state(a.receipt), 'regate')
    require(effect in ('mark', 'keep'), 'invalid regate transition')
    if effect == 'mark':
        save_record(path, dict(a.receipt, stale=True))
    subject = f'chore({a.ticket}): merge {a.base} into {a.branch}'
    with trial_tree(a, a.head, a.target, subject) as (tree, commit):
        tree_id = git(tree, 'rev-parse', 'HEAD^{tree}')
        results = run_gates(a, tree, '', commit)
    _, effect = receipt_step(state, 'pass')
    require(effect == 'replace', 'invalid regate transition')
    save_record(path, dict(base=a.target, tip=a.head, tree=tree_id, gates=results))


def candidates(a):
    # Drive discovery from live PRs, not historical or retired loop records.
    pulls = json.loads(output('gh', 'pr', 'list', '--repo', a.repo, '--state', 'open', '--base', a.base, '--limit', '1000',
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
        if item.linked:
            remote = git(item.git_repo, 'ls-remote', '--heads', 'origin', 'refs/heads/' + item.branch).split('\t')[0]
            require(remote == item.head, f'{item.ticket}: PR head differs from origin')
        else:
            require(git('.', 'rev-parse', 'refs/remotes/origin/' + item.branch) == item.head,
                    f'{item.ticket}: PR head differs from origin')
        yield item


def trial_merge(item, base, commands):
    subject = f'chore({item.ticket}): merge {item.branch} into {item.base}'
    with trial_tree(item, base, item.head, subject, repo=item.git_repo) as (tree, commit):
        combined = list(dict.fromkeys(commands + item.gate))
        run_gates(item, tree, '', commit, commands=combined)
        return commit, combined


def queue(a):
    repo_only()
    with ask.git_lock():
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
    with ask.git_lock():
        require(base_now(a) == (a.default, a.base, a.target), 'base moved; rerun queue --gate')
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
    'regate': (check_regate, regate),
    'publish': (check_publish, merge, documents, gates, push, pull_request),
    'records': (check_records, records_tree, records_commit, push, pull_request, remove_tree),
    'retire': (check_retire, sync_main, verify_merged, ticket, file_staging_step, retarget_stacked,
               remove_issue_chats, build_previews, try_it_previews, remove_terminals, remove_scratch, remove_tree,
               remove_branch),
}


TARGETS = {
    merge: 'base', sync_main: 'base', verify_merged: 'branch', gates: 'branch', push: 'branch',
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
    publish.add_argument('--gate', action='append')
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
    reason = retire.add_mutually_exclusive_group(required=True)
    reason.add_argument('--close')
    reason.add_argument('--design-round', action='store_true', help='keep tickets open after mockups')
    retire.add_argument('--discard-design-branch', action='store_true', help='discard mockups without image proof')
    forms = '--keep requires exactly one of --step, --question or --waits-on'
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
    retire.add_argument('--only-primary', action='store_true')
    records = commands.add_parser('records')
    records.add_argument('--ticket')
    records.add_argument('--title')
    records.add_argument('--list', action='store_true', help='show paths and counts without publishing')
    records.add_argument('--folder', action='append', choices=FOLDERS, help='limit to this folder (repeatable)')
    a = parser.parse_args()
    if a.command == 'records' and not a.list and not (a.ticket and a.title):
        records.error('--ticket and --title are required unless listing')
    if a.command == 'retire':
        selected = [v for v in (a.step, a.question, a.waits_on) if v is not None]
        if (len(selected) != int(a.keep is not None) or any(not v.strip() for v in selected)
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
    with ExitStack() as a.locks:
        return execute(a)


def execute(a):
    plan = PLANS[a.command]
    index, effect = step(plan, -1, True)
    checkout_phase = None
    while effect:
        try:
            # Keep a consistent checkout across adjacent Git steps. Sync takes
            # its own lock; gates and waits must not retain the checkout.
            if effect in (queue, hand_over, documents, gates, regate, install, sync_main, ticket, file_staging_step,
                          retarget_stacked, build_previews, try_it_previews, remove_issue_chats, remove_terminals,
                          remove_scratch, pull_request):
                if checkout_phase:
                    checkout_phase.close()
                    checkout_phase = None
            elif not checkout_phase:
                checkout_phase = a.locks.enter_context(ExitStack())
                checkout_phase.enter_context(ask.git_lock())
            detail = effect(a)
            if effect is check_records and a.list:
                print(*a.files, a.counts, sep='\n')
                return 0
            if effect is check_retire:
                if a.unchanged or a.mockups:
                    plan = tuple(f for f in plan if f is not verify_merged)
                if not a.close:
                    plan = tuple(f for f in plan if f is not remove_issue_chats)
                if a.linked:
                    plan = tuple(f for f in plan if f not in (sync_main, verify_merged))
                else:
                    plan = tuple(f for f in plan if f not in (file_staging_step, retarget_stacked))
                if not a.terminal:
                    plan = tuple(f for f in plan if f not in (remove_terminals, remove_scratch))
            result = 'ok'
            if effect in (remove_issue_chats, remove_terminals, remove_scratch) and detail:
                result += ' removed ' + ' '.join(detail)
            if effect is ticket and a.mockups:
                result = 'open for design approval'
            elif effect is ticket:
                result = 'closed' if a.close else 'open on hold' if a.waits_on else f"open, waiting on the owner ({', '.join(a.ask_ids)})"
            if effect is remove_branch and a.unchanged:
                result = 'retired a build with no changes'
            if effect not in (approved, queue) and (effect is not remove_issue_chats or detail):
                print(f'{effect.__name__} {target(a, effect)}: {result}', flush=True)
            if effect is push and a.command == 'publish':
                print(f'Commits made in {a.tree} after this point are not in the pull request.', flush=True)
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
            if effect is approved:
                return 2
            if effect is regate:
                print(f'trial failed; resolve and retry closeout.py regate {a.ticket}', file=sys.stderr)
            for label, steps in [('completed', plan[:index]), ('remaining', plan[index:])]:
                print(label + ':', ', '.join(f.__name__ for f in steps) or 'none', file=sys.stderr)
            return 2 if state == 'refused' else 1
        index, effect = step(plan, index, True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
