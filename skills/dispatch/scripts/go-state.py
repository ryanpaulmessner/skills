#!/usr/bin/env python3
"""Report board availability and direct go marks on blocked or deferred tickets.

Run in a docket repo's main checkout. stdout is JSON:
  go_outside_queue  tickets carrying their own go mark that are open or deferred
                    but neither in `docket ready --go` nor running; excludes open
                    tickets accounted blocked_by, includes stalled root and why when available
  unreported        stopped builds with a current report but no open PR
  stale_holds       duplicate asks, owner holds beside a pull in review, closed targets, cleared limit holds, or rescope holds over an hour old;
                    holds already settled in docket carry pull_request_approved, question_answered or step_done and count as work
  limit_holds       holds waiting on an active provider usage limit in limited.json, if any
  ready_to_resume   limit holds whose model mark has cleared or expired, if any
  finished_epics    unclosed epics with at least one child and all descendants closed
  needs_design      Go tickets needing a proposal or revision (id, why), if any
  needs_attention   stopped builds not covered by a wait or review
  skipped           stopped builds needing manual PR checks, if any
  board             work for finished_epics, needs_design, needs_attention, skipped, settled holds, cleared limit holds or unclaimed/unapproved ready tickets, else empty
Exit 1: read failed (unknown). Hidden marks (3) take precedence over empty (4).
Exit 0: work with no hidden marks.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
import fcntl
import json
from pathlib import Path
import re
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


# Legacy docket: stalled returned only tickets and skipped notes.
STOPPED = {'turn_ended', 'build_blocked', 'build_error'}
# A hold whose ask docket already settled: the coordinator must act on it, not report it as waiting.
READY = ('pull_request_approved', 'question_answered', 'step_done')
PULL_URL = re.compile(r'https://github\.com/[^/\s]+/[^/\s]+/pull/[0-9]+')
# in_review: an open pull request with no build terminal; the pull request is the ask.
PICKUPS = {'unclaimed', 'building', 'held', 'waiting_on_you', 'waiting_for_slot', 'needs_design', 'in_review',
           'waiting_for_undo', 'granted', 'map', *STOPPED}
SLOT_JOBS = {'fix_round', 'resume', 'step_up'}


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


def hold_time(stamp):
    # Before 3.11 fromisoformat needs an explicit offset and 3 or 6 fractional
    # digits. Match newer Python's truncation of docket's nanoseconds.
    if sys.version_info < (3, 11) and isinstance(stamp, str):
        if stamp.endswith('Z'):
            stamp = stamp[:-1] + '+00:00'
        stamp = re.sub(r'\.([0-9]+)(?=[+-])', lambda m: '.' + m[1][:6].ljust(6, '0'), stamp)
    return datetime.fromisoformat(stamp)


def read_holds():
    holds = read(['docket', 'hold', '--list', '--json'])
    if not isinstance(holds, dict):
        raise ValueError('invalid docket hold list')
    return holds


def ask_state():
    # Steps are read with history so a done step is seen as settled, not missing.
    asks, settled, open_tickets = {}, {}, set()
    for rows, field, done, flag in ((ticket_rows('question', 'ls'), 'status', 'answered', 'question_answered'),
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
    # Only an owner approval for this exact open pull request at its current head counts.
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
             'age_minutes': (now - hold_time(holds[key]['at'])) // timedelta(minutes=1),
             ready[key]: True} for key in holds if key in ready]


def hold_state(tickets, holds, asks, in_review=frozenset(), ready=None):
    ready = ready or {}
    now = datetime.now(timezone.utc)
    waiting = set()
    dependencies = {}
    limit_models = {}
    for key, hold in holds.items():
        if key in ready:
            continue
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
        if target == 'owner':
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
        age = now - hold_time(hold['at'])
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
                          **({ready[key]: True} if key in ready else {}),
                          **({'limit_cleared': True, 'model': limit_models[key]} if cleared else {})})
    return waiting, stale, limit_holds, ready_to_resume


def slot_waiting(capacity):
    # A finishing job queued in waiting or granted is already waiting for dispatch,
    # not an unreviewed build report.
    waiting = set()
    for field in ('waiting', 'granted'):
        rows = capacity.get(field) if isinstance(capacity, dict) else None
        if not isinstance(rows, list):
            continue
        for row in rows:
            if (isinstance(row, dict) and isinstance(row.get('ticket'), str)
                    and row.get('job') in SLOT_JOBS):
                waiting.add(row['ticket'])
    return waiting


def filter_unreported(reports, capacity=None):
    if not reports:
        return reports
    if capacity is None:
        capacity = read(['docket', 'capacity', '--json'])
    queued_slots = slot_waiting(capacity)
    return [row for row in reports if row['id'] not in queued_slots]


def unreported(tickets, excluded):
    # The loop names the current round's file but records no acknowledgement.
    # An open PR proves publication; until then a report may surface again.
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
                or not re.fullmatch(r'report(?:-r(?:[2-9]|[1-9][0-9]+))?\.md', report.name)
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
    named = {note['id']: note['reason'] for note in notes if isinstance(note, dict)}
    attention, skipped, accounted = [], [], {}
    for row in report['tickets']:
        state = row['accounted']
        accounted[row['id']] = state
        if state['kind'] not in STOPPED:
            continue
        key = row['id']
        entry = {'id': key, 'kind': state['kind'], 'terminal': state['terminal']}
        reason = named.get(key, global_skip)
        if reason:
            skipped.append({**entry, 'reason': reason})
        else:
            attention.append(entry)
    return attention, skipped, accounted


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


def board_limit_holds(report, holds=None, skip=frozenset()):
    candidates = {}
    for row in report.get('tickets', ()):
        if not isinstance(row, dict) or row.get('id') in skip:
            continue
        state = row.get('accounted') or {}
        if state.get('kind') == 'held':
            model = model_fallback.limit_hold_model(state.get('reason'))
            if model:
                candidates[row['id']] = (model, state['reason'])
    for row in report['stale_holds']:
        if row.get('id') in skip:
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
        holds = read_holds() if holds is None else holds
        for key in missing:
            model, reason = cleared[key]
            age_minutes = ((now - hold_time(holds[key]['at'])) // timedelta(minutes=1)
                           if key in holds and 'at' in holds[key] else 0)
            stale.append({'id': key, 'reason': reason, 'age_minutes': age_minutes,
                          'limit_cleared': True, 'model': model})
    return reports, stale, limit_holds, ready_to_resume


def emit(pending, work, outside, needs_design, attention, skipped, reports, stale, finished,
         limit_holds=(), ready_to_resume=()):
    reports = [row for row in reports if not publishing(row['id'])]
    print(json.dumps({"pending_instructions": pending, "go_outside_queue": outside, "board": "work" if work else "empty",
                      **({'needs_design': needs_design} if needs_design else {}),
                      "needs_attention": attention, **({'skipped': skipped} if skipped else {}),
                      "unreported": reports, "stale_holds": stale,
                      **({'limit_holds': list(limit_holds)} if limit_holds else {}),
                      **({'ready_to_resume': list(ready_to_resume)} if ready_to_resume else {}),
                      "finished_epics": finished}, indent=2))
    if outside:
        return 3
    return 0 if work else 4


def main():
    try:
        own, peers = coordinator_scope()
        flags = scope_flags(own, peers)
        pending = instruct.pending()
        if flags and pending:
            owned = owned_ids(own, peers, ticket_rows('ls'), (row['ticket'] for row in pending))
            pending = [row for row in pending if row['ticket'] in owned]
        report = query('stalled', *flags)
        if report is None:
            raise ValueError('docket stalled unavailable')
        keys = ('go_outside_queue', 'needs_design', 'needs_attention', 'skipped_builds',
                'unreported', 'stale_holds', 'finished_epics')
        if 'board' in report and all(key in report for key in keys):
            if report['unreported'] is None:
                raise ValueError(report.get('unreported_reason') or 'unknown unreported builds')
            if report['board'] not in ('empty', 'work') or any(
                    not isinstance(report[k], list) or any(not isinstance(row, dict) or not row.get('id')
                                                          for row in report[k]) for k in keys):
                raise ValueError('invalid docket stalled board')
            holds = read_holds()
            asks, settled, _ = ask_state()
            ready = hold_ready(holds, settled)
            if flags and ready:
                owned = owned_ids(own, peers, ticket_rows('ls'), list(ready))
                ready = {key: flag for key, flag in ready.items() if key in owned}
            outside, needs_design, attention, skipped, _, _, finished = (report[key] for key in keys)
            reports, stale, limit_holds, ready_to_resume = board_limit_holds(report, holds, skip=ready.keys())
            reports = filter_unreported(reports)
            stale = [row for row in stale if row['id'] not in ready] + ready_entries(holds, ready)
            return emit(pending, report['board'] == 'work' or bool(ready) or bool(ready_to_resume),
                        outside, needs_design, attention, skipped, reports, stale, finished,
                        limit_holds=limit_holds, ready_to_resume=ready_to_resume)

        # Legacy docket: reconstruct the board from the original stalled rows.
        all_tickets = tickets = ticket_rows("ls")
        if flags:
            owned = owned_ids(own, peers, tickets, (row['id'] for row in tickets))
            tickets = [row for row in tickets if row['id'] in owned]
        queued = {}
        needs_design = []
        for row in ticket_rows("ready", "--go", *flags):
            key, pickup = row["id"], row["pickup"]
            if pickup not in PICKUPS:
                raise ValueError(f"unknown pickup for {key}: {pickup}")
            queued[key] = pickup
            if pickup == "needs_design":
                why = row.get("why")
                if why == "pending":
                    continue
                if why not in ("missing", "incomplete", "not_approved"):
                    raise ValueError(f"unknown needs_design why for {key}: {why}")
                needs_design.append({"id": key, "why": why})
        ready = {t["id"] for t in ticket_rows("ready")
                 if (not flags or t["id"] in owned) and t["status"] == "open" and t["type"] != "epic"}
        # Queue membership includes approvals inherited from a parent epic.
        attention, skipped, accounted = stopped_builds(report)
        work = (bool(needs_design or attention or skipped)
                or bool({"unclaimed", "granted"} & set(queued.values()))
                or not ready.issubset(queued))
        outside = []
        for ticket in tickets:
            if ticket["status"] not in ("open", "deferred") or ticket["type"] == "epic":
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
        capacity = None
        if outside:
            # Ready omits live builds even before they claim their tickets.
            capacity = read(["docket", "capacity", "--json"])
            if capacity["running"] is None:
                raise ValueError("cannot verify live ticket labels")
            running = set(capacity["ids"])
            outside = [row for row in outside if row["id"] not in running]
        # A second failed PR read must not hide builds flagged for manual checks.
        excluded = {row['id'] for row in skipped}
        asks, settled, open_tickets = ask_state()
        excluded |= open_tickets
        in_review = {key for key, state in accounted.items() if state['kind'] == 'in_review'}
        holds = read_holds()
        ready = hold_ready(holds, settled)
        waiting, stale, limit_holds, ready_to_resume = hold_state(all_tickets, holds, asks, in_review, ready)
        if flags:
            stale = [row for row in stale if row['id'] in owned]
            limit_holds = [row for row in limit_holds if row['id'] in owned]
            ready_to_resume = [row for row in ready_to_resume if row['id'] in owned]
        reports = filter_unreported(unreported(tickets, excluded | waiting), capacity)
        finished = finished_epics(tickets)
        work = work or bool(finished or ready_to_resume) or any(flag in row for row in stale for flag in READY)
        return emit(pending, work, outside, needs_design, attention, skipped, reports, stale, finished,
                    limit_holds=limit_holds, ready_to_resume=ready_to_resume)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"go-state: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
