#!/usr/bin/env python3
"""Report board availability and direct go marks on blocked or deferred tickets.

Run in a docket repo's main checkout. stdout is JSON:
  go_outside_queue  tickets carrying their own go mark that are open or deferred
                    but neither in `docket ready --go` nor running
  unreported        stopped builds with a current report but no open PR
  stale_holds       holds over an hour old not waiting on the owner or an unfinished ticket
  board             work if any ready ticket is unclaimed or unapproved, else empty
Exit 1: read failed (unknown). Hidden marks (3) take precedence over empty (4).
Exit 0: work with no hidden marks.
"""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib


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


def stale_holds(tickets):
    holds = read(['docket', 'hold', '--list', '--json'])
    if not isinstance(holds, dict):
        raise ValueError('invalid docket hold list')
    now = datetime.now(timezone.utc)
    candidates = []
    for key, hold in holds.items():
        age = now - datetime.fromisoformat(hold['at'])
        target = hold['waits_on']
        if age > timedelta(hours=1) and target != 'owner':
            candidates.append((target, {'id': key, 'reason': hold['reason'],
                                        'age_minutes': age // timedelta(minutes=1)}))

    # A ticket dependency may belong to another configured checkout.
    statuses = {t['id']: t['status'] for t in tickets}
    missing = {target for target, _ in candidates} - statuses.keys() - {'rescope'}
    if missing:
        config = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'docket/config.toml'
        repos = tomllib.loads(config.read_text())['repos'] if config.exists() else []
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
    return [row for target, row in candidates if statuses.get(target, 'closed') == 'closed']


def unreported(tickets):
    # The loop names the current round's file but records no acknowledgement.
    # An open PR proves publication; until then a report may surface again.
    terminals = None
    reports = []
    for ticket in tickets:
        if ticket['status'] != 'in_progress' or ticket['type'] == 'epic':
            continue
        key = ticket['id']
        loop = Path(read(['docket', 'doc', 'path', 'loop', key, '--json'])['path'])
        if not loop.is_file() or loop.resolve() != Path.cwd() / 'builds' / key / 'loop.md':
            continue
        fields = dict(re.findall(r'^- ([\w ]+): (.+)$', loop.read_text(), re.M))
        if not all(fields.get(k) for k in ('Report', 'Terminal', 'Branch')):
            continue
        report = Path(fields['Report'])
        if (report.parent != loop.parent or report.resolve() != report
                or not re.fullmatch(r'report(?:-r(?:[2-9]|[1-9][0-9]+))?\.md', report.name)
                or not report.is_file()):
            continue
        if terminals is None:
            rows = read(['hc', 'ls', '--all', '--json'])['terminals']
            terminals = {t['address']: t for t in rows}
        build = terminals.get(fields['Terminal'])
        if not build or (build['state'] != 'finished' and build.get('status') not in
                         ('idle', 'done', 'blocked', 'error')):
            continue
        prs = read(['gh', 'pr', 'list', '--head', fields['Branch'], '--state', 'open', '--json', 'url'])
        if not isinstance(prs, list):
            raise ValueError(f'invalid pull request list for {key}')
        if not prs:
            reports.append({'id': key, 'report': str(report)})
    return reports


def main():
    try:
        tickets = ticket_rows("ls")
        queued = {t["id"]: t["pickup"] for t in ticket_rows("ready", "--go")}
        for key, pickup in queued.items():
            if pickup not in ("unclaimed", "building", "held", "waiting_on_you"):
                raise ValueError(f"unknown pickup for {key}: {pickup}")
        ready = {t["id"] for t in ticket_rows("ready")
                 if t["status"] == "open" and t["type"] != "epic"}
        # Queue membership includes approvals inherited from a parent epic.
        work = "unclaimed" in queued.values() or not ready.issubset(queued)
        outside = []
        for ticket in tickets:
            if ticket["status"] not in ("open", "deferred") or ticket["type"] == "epic":
                continue
            # docket ls exposes both legacy ticket marks and Git common-dir marks.
            if ticket.get("go") and ticket["id"] not in queued:
                outside.append({"id": ticket["id"], "title": ticket["title"], "go": True,
                                "status": ticket["status"], "blocked_by": ticket["blocked_by"]})
        if outside:
            # Ready omits live builds even before they claim their tickets.
            capacity = read(["docket", "capacity", "--json"])
            if capacity["running"] is None:
                raise ValueError("cannot verify live ticket labels")
            running = set(capacity["ids"])
            outside = [row for row in outside if row["id"] not in running]
        reports = unreported(tickets)
        stale = stale_holds(tickets)
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        print(f"go-state: {error}", file=sys.stderr)
        return 1
    print(json.dumps({"go_outside_queue": outside, "board": "work" if work else "empty",
                      "unreported": reports, "stale_holds": stale}, indent=2))
    if outside:
        return 3
    return 0 if work else 4


if __name__ == "__main__":
    sys.exit(main())
