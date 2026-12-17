#!/usr/bin/env python3
"""Publish a build, retire it after merge, or publish coordinator records.

Real, wholly untracked .pi/ directories at any depth count as runtime state.
Publish leaves them alone; retire deletes them just before removing the worktree.
"""
import argparse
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

# python -I (as the Stop hook runs these) leaves the script's folder off the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import house_toml
import loop_record
from docket_query import config_path, query, unique_keys

SCRIPTS = Path(__file__).resolve().parent
SYNC = runpy.run_path(str(SCRIPTS / 'sync-main.py'))
LAUNCH = runpy.run_path(str(SCRIPTS / 'launch.py'))
document = LAUNCH['document']
clean_runtime_dirs = LAUNCH['clean_runtime_dirs']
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
    if a.ticket is not None:
        require(re.fullmatch(r'[a-zA-Z0-9][\w.-]*', a.ticket), 'invalid ticket')
    a.default, a.base, a.target = SYNC['checkout_base']()
    a.separate = a.base != a.default
    a.protected = a.target if a.separate else 'HEAD'
    if a.command in ('publish', 'records') and not a.separate:
        require(git('.', 'rev-parse', 'HEAD') == a.target, 'sync main with origin first')
    if a.command != 'approved':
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
    path = document(a.ticket, 'loop')
    try:
        loop = path.read_text()
    except FileNotFoundError as exc:
        raise ValueError(f'no build recorded for {a.ticket}: nothing to publish or retire') from exc
    fields = loop_record.read(a.ticket, loop)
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
    a.base_sha = fields.get('Base SHA')
    a.design = fields['Design']
    a.mockups = a.design == [LAUNCH['DESIGN_ROUND']]
    a.retiring_tip = fields.get('Retiring design tip')
    if a.command == 'publish':
        require(LAUNCH['DESIGN_ROUND'] not in a.design,
                'a design round never publishes; file the design question with its images')
    a.brief = fields.get('Brief')
    require(a.branch not in ('main', 'master', a.default, a.base), 'never operate on a default branch or work branch')
    require(not a.branch.startswith(('-', 'refs/')), 'invalid branch')
    git('.', 'check-ref-format', 'refs/heads/' + a.branch)
    a.pr = document(a.ticket, 'pr').relative_to(Path.cwd())
    if not coordinator or a.mockups:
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


def check_captures(a, approvals):
    summary, evidence, rows = capture_sections(a.template)
    tickets = [line[8:].split() for line in summary if line.startswith('Tickets:')]
    require(len(tickets) == 1 and sorted(tickets[0]) == sorted(a.tickets), 'list all build IDs on Tickets: in Summary')
    designs = [line.removeprefix('Design: ') for line in summary if line.startswith('Design:')]
    require(sorted(designs) == sorted(a.design), 'match Design: lines to the brief in Summary')
    changes = set()
    proposals = set()
    for ticket, record in approvals.items():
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
            image = re.fullmatch(r'!\[[^\[\]]*\]\(([^()\s]+)\)', cell)
            require(image, f'{key}: embed exactly one image in each Before and After cell')
            src = image[1]
            require(re.fullmatch(pattern, src) and src not in proposals, f'{key}: use new pr-assets captures')
            pair.append(src)
        require(pair[0] != pair[1], f'{key}: identical Before and After URLs')
        covered.add(key)
    require(covered == changes, f'missing Before/After in Evidence: {sorted(changes - covered)}')
    captured = f'Captured: {a.target} {a.capture_head}'
    require([line for line in evidence if line.startswith('Captured:')] == [captured],
            f'recapture the final comparison and put "Captured: {a.target} {a.head}" in Evidence')


def check_publish(a):
    build(a)
    require(a.gate and all(g.strip() for g in a.gate), 'provide at least one --gate')
    clean(a)
    a.deletions = set()
    a.files = [a.report] if a.terminal else []
    a.files.append(a.pr)
    for file in a.files:
        require(safe_path(Path.cwd(), file).is_file(), f'missing {file}')
        safe_path(a.tree, file)
    a.reviewed_body = a.pr.read_text()
    approvals = publication_design(a)
    a.marked = bool(approvals)
    text = a.reviewed_body.rstrip()
    body = list(template_lines(text)) if a.marked else text.splitlines()
    require([line for line in body if line in ('## Summary', '## Evidence', '## Merge Danger')]
            == ['## Summary', '## Evidence', '## Merge Danger'] and body[-1] == FOOTER,
            'pr.md needs Summary, Evidence, Merge Danger and final attribution')
    a.pending = Path(git(a.tree, 'rev-parse', '--absolute-git-dir')) / 'closeout-body-pending'
    if a.marked:
        # A body containing the reviewed head cannot be committed into that head.
        a.files.remove(a.pr)
        a.template = body
        a.head = a.capture_head = git(a.tree, 'rev-parse', 'HEAD')
        # Retry a failed gate, push or gh call only at the exact tip publish left.
        if a.pending.exists():
            prior = a.pending.read_text().split()
            if (len(prior) == 3 and prior[:2] == [a.target, a.head]
                    and len(prior[2]) == len(a.head) and re.fullmatch('[0-9a-f]+', prior[2])
                    and f'Captured: {a.target} {prior[2]}' in body):
                a.capture_head = prior[2]
        check_captures(a, approvals)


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
    if a.files:
        run('git', '--literal-pathspecs', 'add', '--', *a.files, cwd=a.tree)
    if git(a.tree, 'diff', '--cached', '--name-only', '-z'):
        run('git', 'commit', '-m', subject, '-m', TRAILER, cwd=a.tree)
    a.head = git(a.tree, 'rev-parse', 'HEAD')


def documents(a):
    a.body = a.pr if a.marked else safe_path(a.tree, a.pr)
    # Keep the edit pending across a failed gate, push or gh call, not across
    # successful publishes (a later GitHub-only edit belongs to its author).
    if a.marked or not a.body.exists() or a.body.read_bytes() != a.pr.read_bytes():
        a.pending.touch()
    commit_files(a, f'docs({a.ticket}): publish change documents')
    if a.marked and a.capture_head != a.head:
        diff = subprocess.run(['git', 'diff', '--quiet', '--ignore-submodules=none', a.capture_head,
                               a.head, '--', '.', ':(exclude)builds'], cwd=a.tree)
        require(diff.returncode == 0,
                f'recapture the final comparison and put "Captured: {a.target} {a.head}" in Evidence')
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


def gates(a):
    for command in a.gate:
        try:
            run('sh', '-ec', command, cwd=a.tree)
        except subprocess.CalledProcessError as error:
            path = gate_log(a, command, error)
            lines = os.fsdecode(error.stdout).splitlines() + os.fsdecode(error.stderr).splitlines()
            failures = [line for line in lines
                        if unittest_failure(line) or cargo_failure(line) or exunit_failure(line)]
            summary = '\n'.join(failures or lines[-20:])
            raise ValueError(f'{error}\nlog: {path}\n{summary}') from error


def posted_body(a):
    """The body sent to GitHub: docket requires Captured to name the pull request's head.

    documents() proved nothing outside builds/ differs between the captured tip and that head.
    """
    return a.reviewed_body.replace(f'Captured: {a.target} {a.capture_head}',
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


def push(a):
    clean(a)
    require(git(a.tree, 'rev-parse', 'HEAD') == a.head, 'commit changed before push')
    require(SYNC['checkout_base']() == (a.default, a.base, a.target), 'base moved; sync and recapture')
    if a.command == 'publish' and a.design:
        approvals = LAUNCH['check_approval'](a.design, a.tickets)
        if approvals:
            require(a.pr.read_text() == a.reviewed_body, 'pr.md changed; review again')
            check_captures(a, approvals)
            check_posted_body(a)
    run('git', 'push', '-u', 'origin', f'{a.branch}:{a.branch}', cwd=a.tree)


def pull_request(a):
    if a.command == 'publish' and a.marked:
        # gh must post the bytes we checked even if the working copy changes during push.
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8') as snapshot:
            snapshot.write(posted_body(a))
            snapshot.flush()
            a.body = snapshot.name
            return post_pull_request(a)
    return post_pull_request(a)


def post_pull_request(a):
    prs = json.loads(output('gh', 'pr', 'list', '--head', a.branch, '--state', 'open',
                            '--json', 'url,baseRefName'))
    require(isinstance(prs, list) and len(prs) <= 1, 'ambiguous pull requests')
    if a.command == 'publish' and a.design:
        LAUNCH['check_approval'](a.design, a.tickets)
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


def require_approval(a, url, *, listed_head=None):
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
    require(target_url == url.rsplit('/pull/', 1)[0], 'gh target differs from the pull request repo')
    need = f"{url}: owner must press Approve on docket's Pull requests tab for the current head"
    try:
        raw = subprocess.check_output(['docket', 'pull', 'show', url, '--json'], stderr=subprocess.PIPE, timeout=10)
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError) as exc:
        raise ValueError(f'approval lookup failed; {need}') from exc
    require(isinstance(record, dict) and record.keys() == {'version', 'pull', 'head', 'approved', 'reason'}
            and type(record['version']) is int and record['version'] == 1 and record['pull'] == url
            and isinstance(record['head'], str) and re.fullmatch('[0-9a-f]{40}', record['head'])
            and (a.pull is not None or record['head'] == listed_head)
            and record['approved'] is True and record['reason'] == 'owner_approved', need)
    print(f'approved {url}')
    print(f"gh pr merge {pull[3]} --merge --match-head-commit {record['head']}")


def approved(a):
    if a.pull is not None:
        checkout(a)
        return require_approval(a, a.pull)
    build(a)
    prs = json.loads(output('gh', 'pr', 'list', '--head', a.branch, '--state', 'all',
                            '--json', 'state,url,headRefName,baseRefName,headRefOid'))
    branch = [pr for pr in prs if pr['headRefName'] == a.branch]
    candidates = [pr for pr in branch if pr['state'] == 'OPEN']
    if not candidates:
        candidates = [pr for pr in branch if pr['state'] == 'MERGED']
    require(candidates, f'no pull request open or merged for {a.branch}')
    require(len(candidates) == 1, 'ambiguous pull requests')
    pr = candidates[0]
    require(pr['baseRefName'] == a.base, 'PR targets a different base')
    url = pr['url']
    if pr['state'] == 'MERGED':
        print(f'already merged {url}')
        return
    require_approval(a, url, listed_head=pr['headRefOid'])


def verify_images(a):
    report = safe_path(Path.cwd(), a.report).read_text()
    repo = output('gh', 'repo', 'view', '--json', 'nameWithOwner', '--jq', '.nameWithOwner')
    pattern = (rf'Image: https://github.com/{re.escape(repo)}/blob/([0-9a-f]{{40}})/'
               r'([\w.-]+)/([\w-][\w.-]*/[\w-][\w.-]*\.png)\?raw=true')
    tip = git('.', 'ls-remote', '--exit-code', 'origin', 'refs/heads/pr-assets').split('\t')[0]
    run('git', 'fetch', '--no-tags', '--no-write-fetch-head', 'origin', tip)
    covered = set()
    for line in report.splitlines():
        if not line.strip().startswith('Image:'):
            require(not re.search(r'https?://\S+\.png\b', line, re.I), 'put every design image on an Image: URL line')
            continue
        match = re.fullmatch(pattern, line)
        require(match and match[2] in a.tickets, f'invalid design image: {line}')
        pin, ticket_id, path = match.groups()
        run('git', 'merge-base', '--is-ancestor', pin, tip)
        image = f'{ticket_id}/{path}'
        entry = git('.', 'ls-tree', pin, '--', image)
        require(entry.startswith('100644 blob ') and int(git('.', 'cat-file', '-s', f'{pin}:{image}')) > 0,
                f'missing pr-assets image: {image}')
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


def check_retire(a):
    build(a)
    require(a.design_round == a.mockups and (not a.discard_design_branch or a.mockups),
            'use --design-round only and always for a design round')
    require(a.mockups or (a.close or a.keep or '').strip(), 'supply a reason')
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
    a.unchanged = (bool(a.base_sha) and bool(git('.', 'branch', '--list', a.branch))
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
        pr = json.loads(output('gh', 'pr', 'view', a.branch, '--json', 'state,url,headRefName,baseRefName'))
        require(pr['state'] == 'MERGED' and pr['headRefName'] == a.branch and pr['baseRefName'] == a.base
                and pr['url'], f'need a MERGED pull request for {a.branch} into {a.base}')
    if os.path.lexists(a.tree):
        clean(a)
    if a.terminal:
        terminals(a)


def sync_main(a):
    if not a.separate:  # checkout_base already fetched and pinned the work tip.
        run(sys.executable, SCRIPTS/'sync-main.py', Path.cwd())


def verify_merged(a):
    # branch -d by itself may only check the feature's upstream, not the base.
    if git('.', 'branch', '--list', a.branch):
        tip = git('.', 'rev-parse', 'refs/heads/' + a.branch)
        require(git('.', 'merge-base', tip, a.protected) == tip, f'{a.branch} tip not merged into {a.base}')
        return tip


def report_finished_epics(parents):
    try:
        report = query('stalled')
        if report is not None and 'finished_epics' in report:
            if not isinstance(report['finished_epics'], list):
                raise ValueError('invalid finished_epics')
            for row in report['finished_epics']:
                if row['id'] in parents:
                    print(f"finished_epic {row['id']}: all {row['children']} children closed")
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
                print(f'finished_epic {parent}: all {len(statuses)} children closed')
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.SubprocessError) as error:
        print(f'could not check finished epics: {error}', file=sys.stderr)


def owner_ask(a, target, hold):
    if a.step:
        resume = a.then or f'Read the result and close or continue {target}.'
        fields = dict(ticket=target, state='open', instruction=a.step, then=resume, copy=a.copy)
        create = ['step', 'create', a.step, '--ticket', target, '--then', resume]
        if a.copy:
            create.extend(['--copy', a.copy])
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
    steps = json.loads(output('docket', 'step', 'list', '--json'))
    questions = json.loads(output('docket', 'question', 'ls', '--json'))
    # An owner hold is itself listed as a step; retire replaces it.
    pending = [s for s in steps if s.get('ticket') == target and s['state'] == 'open'
               and not (hold.get('waits_on') == 'owner' and f'-s-hold-{target}-' in s['id'])]
    pending.extend(q for q in questions if q.get('ticket') == target and q['status'] == 'open')
    for record in pending:
        # Older retires used the keep reason as the question title.
        if (all(record.get(key) == value for key, value in fields.items())
                and (a.step or record['title'] in (a.question, a.keep))):
            return record['id'], None
    if pending:
        print(f"refused: {target}: reuse or finish {pending[0]['id']} first", file=sys.stderr)
        raise SystemExit(2)
    return None, ['docket', *create, '--json']


def ticket(a):
    parents = set()
    targets = [a.ticket] if a.only_primary else a.tickets
    if a.step or a.question:
        # Check every target before changing any ticket.
        holds = json.loads(output('docket', 'hold', '--list', '--json'))
        asks = {t: owner_ask(a, t, holds.get(t, {})) for t in targets}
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
                run('docket', 'close', target, '--reason', a.close)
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
                ask, create = asks[target]
                if holds.get(target, {}).get('waits_on') == 'owner':
                    run('docket', 'release', target)
                if create:
                    ask = json.loads(subprocess.check_output(create))['id']
                a.ask_ids.append(ask)
                print(f'{target}: {ask}', flush=True)
                run('docket', 'note', target, a.keep)
    if parents:
        report_finished_epics(parents)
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
        for runtime in clean(a):
            shutil.rmtree(runtime)
        if getattr(a, 'mockups', False) and not a.retiring_tip:
            # A retry after removing the tree must never adopt a different branch tip.
            with document(a.ticket, 'loop').open('a') as loop:
                LAUNCH['note'](loop, 'Retiring design tip', a.tip)
        run('git', 'worktree', 'remove', a.tree)


def remove_branch(a):
    if git('.', 'branch', '--list', a.branch):
        if a.mockups or a.separate:
            # branch -d would check the default checkout or the feature upstream.
            if a.mockups:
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


FOLDERS = SYNC['FOLDERS']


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
    a.files, _ = SYNC['local_records'](a.target if a.separate else None)
    require(a.files, 'nothing to publish')
    a.branch = records_branch(a)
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
    retire.add_argument('ticket')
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
    retire.add_argument('--question', help='ask the owner for confirmation or a choice')
    retire.add_argument('--option', action='append', default=[], help='choice for --question (repeatable)')
    retire.add_argument('--recommend', metavar='TEXT', help='suggested answer for --question')
    retire.add_argument('--evidence', metavar='ITEM', action='append',
                        help='source for --question (repeatable; defaults to the primary ticket)')
    retire.add_argument('--waits-on', metavar='TICKET', help='wait for a non-closed ticket')
    retire.add_argument('--only-primary', action='store_true')
    records = commands.add_parser('records')
    records.add_argument('--ticket', required=True)
    records.add_argument('--title', required=True)
    a = parser.parse_args()
    if a.command == 'retire':
        selected = [v for v in (a.step, a.question, a.waits_on) if v is not None]
        if (len(selected) != int(a.keep is not None) or any(not v.strip() for v in selected)
                or a.waits_on == 'owner'
                or ((a.option or a.recommend is not None or a.evidence) and not a.question)
                or ((a.copy is not None or a.then is not None) and not a.step)):
            parser.exit(2, f'refused: {forms}; --copy/--then need --step, '
                           '--option/--recommend/--evidence need --question\n')
    plan = PLANS[a.command]
    index, effect = step(plan, -1, True)
    while effect:
        try:
            detail = effect(a)
            if effect is check_retire:
                if a.unchanged or a.mockups:
                    plan = tuple(f for f in plan if f is not verify_merged)
                if not a.terminal:
                    plan = tuple(f for f in plan if f is not remove_terminals)
            result = 'ok'
            if effect is remove_terminals and detail:
                result += ' removed ' + ' '.join(detail)
            if effect is ticket and a.mockups:
                result = 'open for design approval'
            elif effect is ticket:
                result = 'closed' if a.close else 'open on hold' if a.waits_on else f"open, waiting on the owner ({', '.join(a.ask_ids)})"
            if effect is remove_branch and a.unchanged:
                result = 'retired a build with no changes'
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
            if effect is approved:
                return 2
            for label, steps in [('completed', plan[:index]), ('remaining', plan[index:])]:
                print(label + ':', ', '.join(f.__name__ for f in steps) or 'none', file=sys.stderr)
            return 2 if state == 'refused' else 1
        index, effect = step(plan, index, True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
