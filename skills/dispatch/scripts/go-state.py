#!/usr/bin/env python3
"""Report board availability and direct go marks on blocked or deferred tickets.

Run in a docket repo's main checkout. Use --grants for a coordinator's capacity
read (which can lift a project pause). stdout is JSON:
  go_outside_queue  tickets carrying their own go mark that are open or deferred
                    but neither in `docket ready --go` nor running; excludes open
                    tickets accounted blocked_by, includes stalled root and why when available;
                    never wayfinder (`wayfinder:*` label) map tickets
  map               Go'd wayfinder tickets and map epics, worked by their map session:
                    never work, slot, outside queue or stalled
  unreported        stopped builds whose current report still needs review and has no open PR
  send_back         research reports returned for revision (id, question), if any
  stale_holds       duplicate asks, owner holds beside a pull in review, closed targets, abandoned publish waits, cleared limit holds, or rescope holds over an hour old;
                    holds already settled in docket carry pull_request_approved, question_answered or step_done and count as work
  limit_holds       holds waiting on an active provider usage limit in limited.json, if any
  ready_to_resume   cleared limit holds or holds whose parked repo has returned, if any
  finished_epics    unclosed epics with at least one child and all descendants closed
  needs_design      Go tickets needing a proposal or revision (id, why), if any
  granted          live grant entries from `docket capacity --json`, if any
  waiting_for_slot  slot waits (id, prepared), if any; prepared means an unlaunched
                    build has a filled brief and an existing recorded worktree
  pending_abandons  accepted typed abandonments for the current build, if any
  needs_attention   stopped builds needing attention, including builds outside Go with no current report
  skipped           stopped builds needing manual PR checks, if any
  board             work for pending_abandons, grants, finished_epics, needs_design, needs_attention,
                    skipped, send_back or unclaimed/unapproved ready tickets, else empty
Exit 1: read failed (unknown). Hidden marks (3) take precedence over empty (4).
Exit 0: work with no hidden marks.
"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import fcntl
import json
from pathlib import Path
import re
from stat import S_ISREG
import subprocess
import sys

# python -I (as the Stop hook runs these) leaves the script's folder off the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from docket_query import config_path, query
from github_origin import origin_repo
import house_toml
import loop_record
import instruct
import model_fallback
from launch import coordinator_scope, owned_ids, scope_flags


NATIVE_STOP = {'done': 'turn_ended', 'idle': 'turn_ended',
               'blocked': 'build_blocked', 'error': 'build_error'}
# Legacy docket: stalled returned only tickets and skipped notes.
STOPPED = set(NATIVE_STOP.values())
REPORT_NAME = re.compile(r'report(-r(?:[2-9]|[1-9][0-9]+))?\.md')
REVIEW_NAME = re.compile(r'review(-r(?:[2-9]|[1-9][0-9]+))?\.md')
# in_review: an open pull request with no build terminal; the pull request is the ask.
# granted: docket-nwi.13 holds a slot for this job; launch.py starts or sends it now.
PICKUPS = {'unclaimed', 'building', 'held', 'waiting_on_you', 'waiting_for_slot', 'granted', 'needs_design',
           'in_review', 'waiting_for_undo', 'map', *STOPPED}


def read(command, cwd=None):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError(f"{' '.join(command)} exited {result.returncode}: {result.stderr.strip()}")
    return json.loads(result.stdout)


def ticket_rows(*args, cwd=None):
    rows = read(["docket", *args, "--json"], cwd=cwd)
    if not isinstance(rows, list):
        raise ValueError(f"docket {' '.join(args)} did not return a ticket list")
    return rows


def is_map(row):
    labels = row.get('labels') or []
    if not isinstance(labels, list) or any(not isinstance(label, str) for label in labels):
        raise ValueError(f"invalid labels for {row.get('id')}")
    return any(label.startswith('wayfinder:') for label in labels)


def docket_time(stamp):
    # Before 3.11 fromisoformat needs an explicit offset and 3 or 6 fractional
    # digits. Match newer Python's truncation of docket's nanoseconds.
    if sys.version_info < (3, 11) and isinstance(stamp, str):
        if stamp.endswith('Z'):
            stamp = stamp[:-1] + '+00:00'
        stamp = re.sub(r'\.([0-9]+)(?=[+-])', lambda m: '.' + m[1][:6].ljust(6, '0'), stamp)
    return datetime.fromisoformat(stamp)


def active_holds():
    holds = read(['docket', 'hold', '--list', '--json'])
    if not isinstance(holds, dict):
        raise ValueError('invalid docket hold list')
    return holds


# A hold whose ask docket already settled: the coordinator must act on it, not report it as waiting.
READY = ('pull_request_approved', 'question_answered', 'step_done')
PULL_URL = re.compile(r'https://github\.com/[^/\s]+/[^/\s]+/pull/[0-9]+')


def ask_state(questions=None):
    # Steps are read with history so a done step is seen as settled, not missing.
    asks, settled, open_tickets = {}, {}, set()
    if questions is None:
        questions = ticket_rows('question', 'ls')
    for rows, field, done, flag in ((questions, 'status', 'answered', 'question_answered'),
                                    (ticket_rows('step', 'list', '--all'), 'state', 'done', 'step_done')):
        for row in rows:
            is_open = row[field] == 'open'
            if 'id' in row:
                asks[row['id']] = is_open
                if row[field] == done:
                    settled[row['id']] = flag
            if is_open and 'ticket' in row:
                open_tickets.add(row['ticket'])
    return asks, settled, open_tickets


def pull_approved(url):
    # Only the owner's approval of this exact open pull request at its current head counts.
    record = read(['docket', 'pull', 'show', url, '--json'])
    if not isinstance(record, dict) or record.get('version') != 1 or record.get('pull') != url \
            or record.get('approved') is not True or record.get('reason') != 'owner_approved':
        return False
    view = read(['gh', 'pr', 'view', url, '--json', 'headRefOid,state'])
    if not isinstance(view, dict):
        raise ValueError(f'invalid pull request view for {url}')
    return view.get('state') == 'OPEN' and view.get('headRefOid') == record.get('head')


def hold_ready(holds, settled):
    ready = {}
    for key, hold in holds.items():
        target = hold['waits_on']
        if PULL_URL.fullmatch(target):
            if pull_approved(target):
                ready[key] = 'pull_request_approved'
        elif target in settled:
            ready[key] = settled[target]
    return ready


def ready_entries(holds, ready):
    now = datetime.now(timezone.utc)
    return [{'id': key, 'reason': holds[key]['reason'],
             'age_minutes': (now - docket_time(holds[key]['at'])) // timedelta(minutes=1),
             ready[key]: True} for key in holds if key in ready]


def hold_state(tickets, asks, in_review, holds, ready=None):
    ready = ready or {}
    now = datetime.now(timezone.utc)
    waiting = set()
    dependencies = {}
    limit_models = {}
    for key, hold in holds.items():
        if hold['waits_on'] == 'rescope':
            model = model_fallback.limit_hold_model(hold.get('reason'))
            if model:
                limit_models[key] = model
    marks = model_fallback.limits() if limit_models else {}
    limit_holds = []
    ready_to_resume = []
    for key, hold in holds.items():
        if key in ready:
            continue
        if key in limit_models:
            model = limit_models[key]
            if model in marks:
                waiting.add(key)
                limit_holds.append({'id': key, 'model': model, 'reason': hold['reason'],
                                    'until': marks[model]['until']})
            else:
                ready_to_resume.append({'id': key, 'model': model, 'reason': hold['reason']})
            continue
        target = hold['waits_on']
        if publish_wait(hold):
            if publishing(key):
                waiting.add(key)
        elif target == 'owner':
            waiting.add(key)
        elif target in asks or hold.get('ask_text') or re.match(r'^[^-]+-[qs]-', target):
            # Docket retains remote or inconclusive links until it confirms closure.
            if asks.get(target, True):
                waiting.add(key)
        elif target != 'rescope':
            dependencies[key] = target

    # A ticket dependency may belong to another configured checkout.
    statuses = {t['id']: t['status'] for t in tickets}
    missing = set(dependencies.values()) - statuses.keys()
    if missing:
        config = config_path()
        repos = house_toml.loads(config.read_text())['repos'] if config.exists() else []
        if not isinstance(repos, list):
            raise ValueError('invalid docket repos')
        for repo in repos:
            path = Path(repo).expanduser().resolve()
            if path == Path.cwd():
                continue
            statuses.update((t['id'], t['status']) for t in ticket_rows('ls', cwd=path)
                            if t['id'] in missing)
            missing.difference_update(statuses)
            if not missing:
                break
    waiting.update(key for key, target in dependencies.items()
                   if statuses.get(target) != 'closed')
    stale = []
    for key, hold in holds.items():
        age = now - docket_time(hold['at'])
        duplicate = hold.get('other_open_ask')
        # The pull request on the owner's Pull requests tab is already the ask.
        beside_pull = hold['waits_on'] == 'owner' and key in in_review
        cleared = key in limit_models and key not in waiting
        grace = hold['waits_on'] == 'rescope' and key not in limit_models and age <= timedelta(hours=1)
        if duplicate or beside_pull or key in ready or (key not in waiting and not grace):
            stale.append({'id': key, 'reason': hold['reason'],
                          'age_minutes': age // timedelta(minutes=1),
                          **({'other_open_ask': duplicate} if duplicate else {}),
                          **({'pull_request_is_the_ask': True} if beside_pull else {}),
                          **({'limit_cleared': True, 'model': limit_models[key]} if cleared else {}),
                          **({ready[key]: True} if key in ready else {})})
    return waiting, stale, limit_holds, ready_to_resume


def unreported(tickets, excluded):
    # emit filters reviews for both this legacy path and docket's board.
    terminals = None
    reports = []
    for ticket in tickets:
        if ticket['status'] != 'in_progress' or ticket['type'] == 'epic':
            continue
        key = ticket['id']
        if key in excluded:
            continue
        loop = Path(read(['docket', 'doc', 'path', 'loop', key, '--json'])['path'])
        if not loop.is_file() or loop.resolve() != Path.cwd() / 'builds' / key / 'loop.md':
            continue
        fields = loop_record.read(key, loop.read_text())
        if not all(fields.get(k) for k in ('Report', 'Terminal', 'Branch')):
            continue
        report = Path(fields['Report'])
        if (report.parent != loop.parent or report.resolve() != report
                or not REPORT_NAME.fullmatch(report.name)
                or not report.is_file()):
            continue
        if terminals is None:
            rows = read(['hc', 'ls', '--all', '--json'])['terminals']
            chats = read(['hc', 'ls', '--all', '--label', 'role=issue-chat', '--json'])['terminals']
            excluded_addresses = {t['address'] for t in chats}
            terminals = {t['address']: t for t in rows if t['address'] not in excluded_addresses}
        build = terminals.get(fields['Terminal'])
        if not build or (build['state'] != 'finished' and build.get('status') not in
                         ('idle', 'done', 'blocked', 'error')):
            continue
        prs = read(['gh', 'pr', 'list', '--head', fields['Branch'], '--state', 'open', '--json', 'url',
                    '--repo', origin_repo()])
        if not isinstance(prs, list):
            raise ValueError(f'invalid pull request list for {key}')
        if not prs:
            reports.append({'id': key, 'report': str(report)})
    return reports


def finished_epics(tickets):
    parents = {t['id']: t['parent'] for t in tickets if t.get('parent')}
    children = Counter(parents.values())
    unfinished = set()
    for ticket in tickets:
        if ticket['status'] == 'closed':
            continue
        parent = parents.get(ticket['id'])
        while parent and parent not in unfinished:
            unfinished.add(parent)
            parent = parents.get(parent)
    return [{'id': t['id'], 'title': t['title'], 'children': children[t['id']]}
            for t in tickets if t['type'] == 'epic' and t['status'] != 'closed'
            and t['id'] in children and t['id'] not in unfinished]


def stopped_builds(report):
    # Unlike ready --go, stalled checks open pulls before reporting a stopped build.
    notes = report['skipped']
    if not isinstance(notes, list) or not isinstance(report['tickets'], list):
        raise ValueError('invalid docket stalled report')
    global_skip = next((note for note in notes if note == 'Pull request read skipped.'), None)
    attention, skipped, accounted = [], [], {}
    for row in report['tickets']:
        state = row['accounted']
        accounted[row['id']] = state
        if state['kind'] not in STOPPED:
            continue
        key = row['id']
        entry = {'id': key, 'kind': state['kind'], 'terminal': state['terminal']}
        if global_skip:
            skipped.append({**entry, 'reason': global_skip})
        else:
            attention.append(entry)
    return attention, skipped, accounted


def report_newer_than_brief(loop, fields):
    report = Path(fields.get('Report', '')).expanduser()
    if report.parent != loop.parent or not REPORT_NAME.fullmatch(report.name):
        return False
    try:
        report_stat = report.lstat()
    except FileNotFoundError:
        return False
    if not S_ISREG(report_stat.st_mode):
        return False
    brief = Path(fields['Brief']).expanduser()
    if brief.parent != loop.parent:
        raise ValueError(f'invalid current brief for {loop.parent.name}')
    brief_stat = brief.lstat()
    if not S_ISREG(brief_stat.st_mode):
        raise ValueError(f'invalid current brief for {loop.parent.name}')
    return report_stat.st_mtime_ns > brief_stat.st_mtime_ns


def stopped_outside_stalled(tickets, accounted):
    builds = Path.cwd() / 'builds'
    candidates = []
    for ticket in tickets:
        key = ticket['id']
        if key in accounted:
            continue
        loop = builds / key / 'loop.md'
        try:
            if loop.parent.parent != builds or loop.resolve(strict=True) != loop:
                continue
            fields = loop_record.fields(loop.read_text())
        except FileNotFoundError:
            continue
        if fields.get('Terminal') and fields.get('Brief'):
            candidates.append((key, loop, fields))
    if not candidates:
        return []

    listing = read(['hc', 'ls', '--json'])
    rows = listing['terminals']
    if not isinstance(rows, list):
        raise ValueError('invalid hc terminal list')
    recorded_addresses = {fields['Terminal'] for _, _, fields in candidates}
    statuses = {}
    for row in rows:
        address, state = row['address'], row['state']
        if not isinstance(address, str) or not address or not isinstance(state, str) or not state:
            raise ValueError('incomplete hc terminal list')
        if address not in recorded_addresses:
            continue
        status = row.get('status')
        if address in statuses or state != 'live' or status not in (None, 'working', *NATIVE_STOP):
            raise ValueError('incomplete hc terminal list')
        statuses[address] = status

    attention = []
    for key, loop, fields in candidates:
        address = fields['Terminal']
        if address not in statuses and '/' in address:
            machine = address.split('/', 1)[0]
            if not any(row['name'] == machine and row['state'] == 'connected'
                       for row in listing.get('machines', [])):
                raise ValueError(f'incomplete hc terminal list for {machine}')
        if statuses.get(address) not in NATIVE_STOP:
            continue
        detail = read(['hc', 'get', address, '--json'])
        labels = detail['labels']
        if (detail['address'] != address or detail['state'] != 'live' or not isinstance(labels, dict)
                or any(not isinstance(value, str) for value in labels.values())):
            raise ValueError(f'incomplete hc detail for {address}')
        if labels.get('ticket') != key or labels.get('role') == 'issue-chat' or labels.get('scratch') == '1':
            continue
        native = detail['status']
        status = None if native is None else native['state']
        if status not in (None, 'working', *NATIVE_STOP):
            raise ValueError(f'invalid hc status for {address}')
        kind = NATIVE_STOP.get(status)
        if kind and not report_newer_than_brief(loop, fields):
            attention.append({'id': key, 'kind': kind, 'terminal': address})
    return attention


def publishing(ticket):
    # The lock survives as an empty file. Only contention means a live publish.
    if not re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket):
        raise ValueError('invalid unreported ticket')
    path = Path('.git') / f'dispatch-publish-{ticket}.lock'
    if not path.is_file() or path.is_symlink():
        return False
    with path.open() as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def publish_wait(hold):
    target = hold.get('waits_on')
    return (isinstance(target, str) and re.fullmatch(r'[a-zA-Z0-9][\w.-]*', target)
            and hold.get('reason') == f'Publish queued behind {target}')


def abandoned_publish_waits(board, stale):
    seen = {row['id'] for row in stale}
    candidates = []
    for row in board.get('tickets', ()):
        key, state = row['id'], row.get('accounted') or {}
        reason = state.get('reason')
        if (key not in seen and state.get('kind') == 'held' and isinstance(reason, str)
                and reason.startswith('Publish queued behind ') and not publishing(key)):
            candidates.append(key)
    if not candidates:
        return []
    holds = active_holds()  # Recheck after the lock probe: a normal exit releases its hold.
    now = datetime.now(timezone.utc)
    return [dict(id=key, reason=holds[key]['reason'],
                 age_minutes=(now - docket_time(holds[key]['at'])) // timedelta(minutes=1))
            for key in candidates if key in holds and publish_wait(holds[key]) and not publishing(key)]


def reviewed(ticket):
    loop = Path.cwd() / 'builds' / ticket / 'loop.md'
    if not loop.is_file() or loop.resolve() != loop:
        return False
    text = loop.read_text()
    return loop_record.reviewed(text, loop_record.current_report(text))


def has_newer_review_file(row):
    report_path = row.get('report')
    if not isinstance(report_path, str) or not report_path:
        return False
    folder = Path.cwd() / 'builds' / row['id']
    report = Path(report_path)
    if report.parent != folder or not REPORT_NAME.fullmatch(report.name) or folder.resolve() != folder:
        return False
    try:
        report_stat = report.lstat()
        if not S_ISREG(report_stat.st_mode):
            return False
        for review in folder.iterdir():
            if not REVIEW_NAME.fullmatch(review.name):
                continue
            try:
                review_stat = review.lstat()
            except OSError:
                continue
            if S_ISREG(review_stat.st_mode) and review_stat.st_mtime_ns > report_stat.st_mtime_ns:
                return True
    except OSError:
        return False
    return False


def board_limit_holds(report, parked):
    candidates = {}
    for row in report.get('tickets', ()):
        if not isinstance(row, dict) or row.get('id') in parked:
            continue
        state = row.get('accounted') or {}
        if state.get('kind') == 'held':
            model = model_fallback.limit_hold_model(state.get('reason'))
            if model:
                candidates[row['id']] = (model, state['reason'])
    for row in report['stale_holds']:
        if row['id'] in parked:
            continue
        model = model_fallback.limit_hold_model(row.get('reason'))
        if model and row['id'] not in candidates:
            candidates[row['id']] = (model, row['reason'])
    if not candidates:
        return report['unreported'], report['stale_holds'], [], []
    marks = model_fallback.limits()
    waiting = set()
    limit_holds = []
    ready_to_resume = []
    cleared = {}
    for key, (model, reason) in candidates.items():
        if model in marks:
            waiting.add(key)
            limit_holds.append({'id': key, 'model': model, 'reason': reason, 'until': marks[model]['until']})
        else:
            ready_to_resume.append({'id': key, 'model': model, 'reason': reason})
            cleared[key] = (model, reason)
    reports = [row for row in report['unreported'] if row['id'] not in waiting]
    stale = []
    seen = set()
    for row in report['stale_holds']:
        key = row['id']
        if key in waiting and not row.get('other_open_ask') and not row.get('pull_request_is_the_ask'):
            continue
        seen.add(key)
        if key in cleared:
            stale.append({**row, 'limit_cleared': True, 'model': cleared[key][0]})
        else:
            stale.append(row)
    missing = [key for key in cleared if key not in seen]
    if missing:
        now = datetime.now(timezone.utc)
        holds = active_holds()
        for key in missing:
            model, reason = cleared[key]
            age_minutes = ((now - docket_time(holds[key]['at'])) // timedelta(minutes=1)
                           if key in holds and 'at' in holds[key] else 0)
            stale.append({'id': key, 'reason': reason, 'age_minutes': age_minutes,
                          'limit_cleared': True, 'model': model})
    return reports, stale, limit_holds, ready_to_resume


def research_send_backs(reports, questions):
    candidates = {row['id'] for row in reports}
    latest = {}
    for question in questions:
        key = question.get('ticket')
        if key not in candidates or question.get('kind') != 'review':
            continue
        order = (question['created'], question['id'])
        if key not in latest or order > latest[key][0]:
            latest[key] = (order, question)

    send_back = {}
    for row in reports:
        key = row['id']
        if key not in latest:
            continue
        _, question = latest[key]
        if question['status'] != 'answered':
            continue
        verdict = (question.get('answer') or {}).get('review') or {}
        if verdict.get('decision') != 'send_back':
            continue
        try:
            modified = Path(row['report']).stat().st_mtime
        except FileNotFoundError:
            continue
        # Docket's verdict has no round or report path. A later report is new work to review.
        if modified <= docket_time(question['answered']).timestamp():
            send_back[key] = question['id']
    return send_back


def build_prepared(ticket):
    if not re.fullmatch(r'[a-zA-Z0-9][\w.-]*', ticket):
        return False
    loop = Path.cwd() / 'builds' / ticket / 'loop.md'
    try:
        if not loop.is_file() or loop.resolve() != loop:
            return False
        fields = loop_record.fields(loop.read_text())
        if (fields.get('Tickets', '').split()[:1] != [ticket] or fields.get('Author') == 'coordinator'
                or {'Launch', 'Terminal', 'Round HEAD'} & fields.keys()
                or not all(fields.get(key) for key in ('Brief', 'Worktree'))):
            return False
        brief = Path(fields['Brief']).expanduser()
        tree = Path(fields['Worktree']).expanduser()
        if (brief.parent != loop.parent or brief.is_symlink() or not brief.is_file()
                or not tree.is_absolute() or not tree.is_dir()):
            return False
        text = brief.read_text()
        return bool(text.strip()) and '<<FILL:' not in text
    except FileNotFoundError:
        return False  # Preparation or retirement can race this read.


# Finishing jobs queued or granted a slot already wait for dispatch; their reports are not unreviewed.
SLOT_JOBS = ('fix_round', 'resume', 'step_up')


def emit(pending, work, outside, needs_design, attention, skipped, reports, stale, finished,
         limit_holds=(), ready_to_resume=(), maps=(), slot_waits=(), grants=(), questions=None,
         capacity=None, abandons=()):
    work = work or bool(grants or abandons)
    reports = [row for row in reports if not publishing(row['id']) and not reviewed(row['id'])]
    send_back = {}
    if reports:
        if questions is None:
            questions = ticket_rows('question', 'ls')
        send_back = research_send_backs(reports, questions)
    waiting = (capacity or {}).get('waiting', [])
    slot_jobs = set()
    if isinstance(waiting, list):
        slot_jobs = {row['ticket'] for row in waiting if isinstance(row, dict)
                     and row.get('job') in SLOT_JOBS and isinstance(row.get('ticket'), str)}
    slot_jobs.update(row['ticket'] for row in grants if row.get('job') in SLOT_JOBS)
    reports = [row for row in reports if row['id'] not in send_back and row['id'] not in slot_jobs
               and not has_newer_review_file(row)]
    work = work or bool(send_back)
    waiting_for_slot = [{'id': key, 'prepared': build_prepared(key)} for key in slot_waits]
    print(json.dumps({"pending_instructions": pending, "go_outside_queue": outside, "board": "work" if work else "empty",
                      **({'pending_abandons': abandons} if abandons else {}),
                      **({'granted': grants} if grants else {}),
                      **({'waiting_for_slot': waiting_for_slot} if waiting_for_slot else {}),
                      **({'map': list(maps)} if maps else {}),
                      **({'needs_design': needs_design} if needs_design else {}),
                      "needs_attention": attention, **({'skipped': skipped} if skipped else {}),
                      "unreported": reports, "stale_holds": stale,
                      **({'send_back': [{'id': key, 'question': question} for key, question in send_back.items()]}
                         if send_back else {}),
                      **({'limit_holds': list(limit_holds)} if limit_holds else {}),
                      **({'ready_to_resume': list(ready_to_resume)} if ready_to_resume else {}),
                      "finished_epics": finished}, indent=2))
    if outside:
        return 3
    return 0 if work else 4


def scoped_tickets(tickets, own, peers):
    if not (own or peers):
        return tickets
    owned = owned_ids(own, peers, tickets, (row['id'] for row in tickets))
    return [row for row in tickets if row['id'] in owned]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--grants', action='store_true',
                        help="read live grants as the project's coordinator (can lift a project pause)")
    args = parser.parse_args()
    try:
        own, peers = coordinator_scope()
        flags = scope_flags(own, peers)
        pending = instruct.pending_instructions()
        abandons = instruct.pending_abandons()
        # Background rechecks and Stop hooks are not acknowledgements of lapsed grants.
        capacity = None
        grants = []
        if args.grants:
            capacity = query('capacity')
            if capacity is None:
                raise ValueError('docket capacity unavailable')
            grants = capacity.get('granted', [])  # Legacy docket has no grant list.
            if not isinstance(grants, list) or any(
                    not isinstance(row, dict) or not isinstance(row.get('ticket'), str) for row in grants):
                raise ValueError('invalid docket capacity grants')
        report = query('stalled', *flags)
        if report is None:
            raise ValueError('docket stalled unavailable')
        all_tickets = None
        if flags and (pending or grants or abandons):
            all_tickets = ticket_rows('ls')
            targets = {row['ticket'] for row in pending + grants + abandons}
            owned = owned_ids(own, peers, all_tickets, targets)
            pending = [row for row in pending if row['ticket'] in owned]
            grants = [row for row in grants if row['ticket'] in owned]
            abandons = [row for row in abandons if row['ticket'] in owned]
        keys = ('go_outside_queue', 'needs_design', 'needs_attention', 'skipped_builds',
                'unreported', 'stale_holds', 'finished_epics')
        if 'board' in report and all(key in report for key in keys):
            if report['unreported'] is None:
                raise ValueError(report.get('unreported_reason') or 'unknown unreported builds')
            if report['board'] not in ('empty', 'work') or any(
                    not isinstance(report[k], list) or any(not isinstance(row, dict) or not row.get('id')
                                                          for row in report[k]) for k in keys):
                raise ValueError('invalid docket stalled board')
            # Docket owns parked hold accounting and confirms returns in this scoped board read.
            parked = report.get('parked_holds', {})
            if not isinstance(parked, dict) or any(
                    not isinstance(row, dict) or not isinstance(row.get('parked_repo'), str)
                    for row in parked.values()):
                raise ValueError('invalid docket parked holds')
            reports, stale, limit_holds, ready_to_resume = board_limit_holds(report, parked)
            ready_to_resume.extend({'id': key, 'parked_repo': row['parked_repo']}
                                   for key, row in parked.items() if row.get('ready_to_resume') is True)
            abandoned = abandoned_publish_waits(report, stale)
            stale = [*stale, *abandoned]
            if all_tickets is None:
                all_tickets = ticket_rows('ls')
            tickets = scoped_tickets(all_tickets, own, peers)
            stalled_rows = report.get('tickets', ())
            accounted = {row['id'] for row in stalled_rows}
            accounted.update(row['id'] for row in report['needs_attention'] + report['skipped_builds'])
            extra_attention = stopped_outside_stalled(tickets, accounted)
            extra_ids = {row['id'] for row in extra_attention}
            reports = [row for row in reports if row['id'] not in extra_ids]
            holds = active_holds()
            ready = {}
            if any(hold['waits_on'] not in ('owner', 'rescope') for hold in holds.values()):
                ready = hold_ready(holds, ask_state()[1])
                visible = {row['id'] for row in tickets}
                ready = {key: flag for key, flag in ready.items() if not flags or key in visible}
            stale = [row for row in stale if row['id'] not in ready] + ready_entries(holds, ready)
            limit_holds = [row for row in limit_holds if row['id'] not in ready]
            ready_to_resume = [row for row in ready_to_resume if row['id'] not in ready]
            work = report['board'] == 'work' or bool(ready_to_resume or abandoned or extra_attention or ready)
            slot_waits = (row['id'] for row in stalled_rows
                          if (row.get('accounted') or {}).get('kind') == 'waiting_for_slot')
            return emit(pending, work, report['go_outside_queue'], report['needs_design'],
                        report['needs_attention'] + extra_attention, report['skipped_builds'], reports, stale,
                        report['finished_epics'], limit_holds=limit_holds, ready_to_resume=ready_to_resume,
                        slot_waits=slot_waits, grants=grants, capacity=capacity, abandons=abandons)

        # Legacy docket: reconstruct the board from the original stalled rows.
        if all_tickets is None:
            all_tickets = ticket_rows('ls')
        tickets = scoped_tickets(all_tickets, own, peers)
        owned = {row['id'] for row in tickets}
        queued = {}
        needs_design = []
        maps = []
        for row in ticket_rows("ready", "--go", *flags):
            key, pickup = row["id"], row["pickup"]
            # Until docket emits `map`, a wayfinder label on an unclaimed or slot-waiting row is the map session's.
            if pickup in ("unclaimed", "waiting_for_slot") and is_map(row):
                pickup = "map"
            if pickup not in PICKUPS:
                raise ValueError(f"unknown pickup for {key}: {pickup}")
            queued[key] = pickup
            if pickup == "map":
                maps.append({"id": key, "title": row["title"]})
                continue
            if pickup == "needs_design":
                why = row.get("why")
                if why == "pending":
                    continue
                if why not in ("missing", "incomplete", "not_approved"):
                    raise ValueError(f"unknown needs_design why for {key}: {why}")
                needs_design.append({"id": key, "why": why})
        ready = {t["id"] for t in ticket_rows("ready", *flags)
                 if t["status"] == "open" and t["type"] != "epic"}
        # Queue membership includes approvals inherited from a parent epic.
        holds = active_holds()
        attention, skipped, accounted = stopped_builds(report)
        work = (bool(needs_design or attention or skipped) or "unclaimed" in queued.values()
                or "granted" in queued.values() or not ready.issubset(queued))
        outside = []
        for ticket in tickets:
            if ticket["status"] not in ("open", "deferred") or ticket["type"] == "epic" or is_map(ticket):
                continue
            # docket ls exposes both legacy ticket marks and Git common-dir marks.
            if ticket.get("go") and ticket["id"] not in queued:
                state = accounted.get(ticket["id"], {})
                if ticket["status"] == "open" and state.get("kind") in ("blocked_by", "waiting_for_undo"):
                    continue
                entry = {"id": ticket["id"], "title": ticket["title"], "go": True,
                         "status": ticket["status"], "blocked_by": ticket["blocked_by"]}
                if state.get("kind") == "stalled":
                    entry.update({k: state[k] for k in ("root", "why") if k in state})
                outside.append(entry)
        if outside:
            # Ready omits live builds even before they claim their tickets.
            if capacity is None:
                capacity = read(["docket", "capacity", "--json"])
            if capacity["running"] is None:
                raise ValueError("cannot verify live ticket labels")
            running = set(capacity["ids"])
            outside = [row for row in outside if row["id"] not in running]
        # A second failed PR read must not hide builds flagged for manual checks.
        excluded = {row['id'] for row in skipped}
        questions = ticket_rows('question', 'ls')
        asks, settled, open_tickets = ask_state(questions)
        excluded |= open_tickets
        in_review = {key for key, state in accounted.items() if state['kind'] == 'in_review'}
        waiting, stale, limit_holds, ready_to_resume = hold_state(
            all_tickets, asks, in_review, holds, hold_ready(holds, settled))
        if flags:
            stale = [row for row in stale if row['id'] in owned]
            limit_holds = [row for row in limit_holds if row['id'] in owned]
            ready_to_resume = [row for row in ready_to_resume if row['id'] in owned]
        extra_attention = stopped_outside_stalled(tickets, accounted.keys())
        reports = unreported(tickets, excluded | waiting | {row['id'] for row in extra_attention})
        attention.extend(extra_attention)
        finished = finished_epics(tickets)
        work = work or bool(finished or ready_to_resume or extra_attention
                            or any(publish_wait(holds.get(row['id'], {})) for row in stale)
                            or any(flag in row for row in stale for flag in READY))
        slot_waits = (key for key, pickup in queued.items() if pickup == 'waiting_for_slot')
        return emit(pending, work, outside, needs_design, attention, skipped, reports, stale, finished,
                    limit_holds=limit_holds, ready_to_resume=ready_to_resume, maps=maps,
                    slot_waits=slot_waits, grants=grants, questions=questions, capacity=capacity,
                    abandons=abandons)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"go-state: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
