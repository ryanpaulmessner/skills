"""Shared branch-name recognition rule matching Docket's branch_ticket_id.

Source of truth: crates/docket-core/src/pull/recorded.rs (branch_ticket_id)
and crates/docket-core/src/ticket.rs (valid_id).
"""

import json
import re
import subprocess

PATTERN = '<kind>/<ticket-id>-<slug>'
_KIND_RE = re.compile(r'^[a-z]+\Z', re.ASCII)
_SLUG_RE = re.compile(r'^[a-z0-9_.-]+\Z', re.ASCII)
_VALID_ID_RE = re.compile(r'^[a-z][a-z0-9_]*-[a-z0-9]+(?:\.[1-9][0-9]*)*\Z', re.ASCII)
_UNRECORDED_REASONS = (
    'unrecorded',
    'unavailable',
    'malformed',
    'unsupported_version',
    'work_branch_unresolved',
    'wrong_pull',
)


def _unique_keys(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError('duplicate key')
    return data


def _valid_slug(slug):
    return (
        bool(slug)
        and not slug.startswith('-')
        and not slug.endswith('-')
        and '..' not in slug
        and bool(_SLUG_RE.match(slug))
    )


def matched_ticket_id(branch, tickets):
    """Return the matching build ticket ID if Docket recognizes branch, else None."""
    if not isinstance(branch, str) or '/' not in branch:
        return None
    kind, rest = branch.split('/', 1)
    if not _KIND_RE.match(kind) or '/' in rest:
        return None
    for ticket in tickets:
        if not isinstance(ticket, str) or not _VALID_ID_RE.match(ticket):
            continue
        prefix = ticket + '-'
        if rest.startswith(prefix) and _valid_slug(rest[len(prefix):]):
            return ticket
    return None


def matches_branch_name(branch, tickets):
    """Return True if branch matches <kind>/<ticket-id>-<slug> for one of tickets."""
    return matched_ticket_id(branch, tickets) is not None


def check_branch_name(branch, tickets):
    """Raise ValueError unless branch matches <kind>/<ticket-id>-<slug> for one of tickets."""
    if matches_branch_name(branch, tickets):
        return
    ticket_list = list(tickets)
    example_id = ticket_list[0] if ticket_list else 'x-1'
    raise ValueError(
        f'branch {branch!r} does not match {PATTERN} '
        f'(e.g. fix/{example_id}-my-change); '
        f'expected one of this build\'s tickets: {", ".join(ticket_list)}'
    )


def needs_recognized_branch(checkout='.'):
    """Return True when Docket requires recognized head branches for checkout.

    Matches Rules::WorkBranch in Docket: linked code repos, and unlinked
    projects whose work branch differs from the default branch. Legacy docket
    versions without `branch --json` return False.
    """
    proc = subprocess.run(
        ['docket', 'branch', '--json'],
        cwd=checkout,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode:
        if proc.returncode == 2 and proc.stderr.startswith("error: unknown command 'branch'."):
            return False
        raise ValueError(proc.stderr.strip() or proc.stdout.strip() or 'docket branch --json failed')
    try:
        data = json.loads(proc.stdout, object_pairs_hook=_unique_keys)
    except (ValueError, RecursionError) as exc:
        raise ValueError('invalid docket branch --json') from exc
    if not isinstance(data, dict):
        raise ValueError('invalid docket branch --json')
    if data.get('code_repo') is not None:
        return True
    default = data.get('default_branch')
    work = data.get('work_branch')
    if not isinstance(default, str) or not isinstance(work, str):
        raise ValueError('invalid docket branch --json: expected default_branch and work_branch names')
    return work != default


def is_pull_recorded(url):
    """Return True if Docket reports url as already recorded (reason != unrecorded)."""
    try:
        raw = subprocess.check_output(
            ['docket', 'pull', 'show', url, '--json'],
            stderr=subprocess.PIPE,
            timeout=10,
        )
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_keys)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError):
        return False
    return (
        isinstance(record, dict)
        and type(record.get('version')) is int
        and record['version'] == 1
        and record.get('pull') == url
        and isinstance(record.get('reason'), str)
        and record['reason'] not in _UNRECORDED_REASONS
    )
