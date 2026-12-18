#!/usr/bin/env python3
"""Report board availability and direct go marks on blocked or deferred tickets.

Run in a docket repo's main checkout. stdout is JSON:
  go_outside_queue  tickets carrying their own go mark that are open or deferred
                    but neither in `docket ready --go` nor running; excludes open
                    tickets accounted blocked_by, includes stalled root and why when available
  unreported        stopped builds with a current report but no open PR
  stale_holds       duplicate asks, owner holds beside a pull in review, closed targets, or rescope holds over an hour old
  finished_epics    unclosed epics with at least one child and all descendants closed
  needs_design      Go tickets needing a proposal or revision (id, why), if any
  needs_attention   stopped builds not covered by a wait or review
  skipped           stopped builds needing manual PR checks, if any
  board             work for finished_epics, needs_design, needs_attention, skipped or unclaimed/unapproved ready tickets, else empty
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
from launch import coordinator_scope, owned_ids, scope_flags


# Legacy docket: stalled returned only tickets and skipped notes.
STOPPED = {'turn_ended', 'build_blocked', 'build_error'}
# in_review: an open pull request with no build terminal; the pull request is the ask.
PICKUPS = {'unclaimed', 'building', 'held', 'waiting_on_you', 'waiting_for_slot', 'needs_design', 'in_review',
           'waiting_for_undo', *STOPPED}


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


def hold_state(tickets, asks, in_review=frozenset()):
    holds = read(['docket', 'hold', '--list', '--json'])
    if not isinstance(holds, dict):
        raise ValueError('invalid docket hold list')
    now = datetime.now(timezone.utc)
    waiting = set()
    dependencies = {}
    for key, hold in holds.items():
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
        grace = hold['waits_on'] == 'rescope' and age <= timedelta(hours=1)
        if duplicate or beside_pull or (key not in waiting and not grace):
            stale.append({'id': key, 'reason': hold['reason'],
                          'age_minutes': age // timedelta(minutes=1),
                          **({'other_open_ask': duplicate} if duplicate else {}),
                          **({'pull_request_is_the_ask': True} if beside_pull else {})})
    return waiting, stale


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


def emit(pending, work, outside, needs_design, attention, skipped, reports, stale, finished):
    reports = [row for row in reports if not publishing(row['id'])]
    print(json.dumps({"pending_instructions": pending, "go_outside_queue": outside, "board": "work" if work else "empty",
                      **({'needs_design': needs_design} if needs_design else {}),
                      "needs_attention": attention, **({'skipped': skipped} if skipped else {}),
                      "unreported": reports, "stale_holds": stale, "finished_epics": finished}, indent=2))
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
            return emit(pending, report['board'] == 'work', *(report[key] for key in keys))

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
        work = (bool(needs_design or attention or skipped) or "unclaimed" in queued.values()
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
        if outside:
            # Ready omits live builds even before they claim their tickets.
            capacity = read(["docket", "capacity", "--json"])
            if capacity["running"] is None:
                raise ValueError("cannot verify live ticket labels")
            running = set(capacity["ids"])
            outside = [row for row in outside if row["id"] not in running]
        # A second failed PR read must not hide builds flagged for manual checks.
        excluded = {row['id'] for row in skipped}
        asks = {}
        for rows, field in ((ticket_rows('question', 'ls'), 'status'),
                            (ticket_rows('step', 'list'), 'state')):
            for row in rows:
                is_open = row[field] == 'open'
                if 'id' in row:
                    asks[row['id']] = is_open
                if is_open and 'ticket' in row:
                    excluded.add(row['ticket'])
        in_review = {key for key, state in accounted.items() if state['kind'] == 'in_review'}
        waiting, stale = hold_state(all_tickets, asks, in_review)
        if flags:
            stale = [row for row in stale if row['id'] in owned]
        reports = unreported(tickets, excluded | waiting)
        finished = finished_epics(tickets)
        work = work or bool(finished)
        return emit(pending, work, outside, needs_design, attention, skipped, reports, stale, finished)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"go-state: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
