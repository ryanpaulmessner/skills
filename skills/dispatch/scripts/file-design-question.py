#!/usr/bin/env python3
"""File the reviewed, pictured question for one ticket from its main checkout."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

import ask
from closeout import check_owner_names
from docket_query import unique_keys

IMAGE = re.compile(r'https://github\.com/[\w.-]+/[\w.-]+/blob/[0-9a-f]{40}/'
                   r'([\w.-]+)/([\w-][\w.-]*)/[\w-][\w.-]*\.png\?raw=true', re.ASCII)


def load_proposal(a):
    draft = json.loads(a.draft.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)
    required = {'title', 'ask', 'design_options'}
    if not isinstance(draft, dict) or not required <= draft.keys() <= required | {'recommendation'}:
        raise ValueError('draft needs title, ask, design_options and optionally recommendation')
    for key in ('title', 'ask'):
        if not ask.norm(draft[key]):
            raise ValueError(f'draft needs non-empty {key}')
        draft[key] = draft[key].strip()
    options = draft['design_options']
    if not isinstance(options, dict) or len(options) < 2:
        raise ValueError('draft needs at least two named options')
    recommendation = draft.get('recommendation')
    if recommendation is not None and (not isinstance(recommendation, str) or recommendation not in options):
        raise ValueError('recommendation must name an option')

    evidence = []
    seen_changes = set()
    for option, changes in options.items():
        if not option.strip() or option != option.strip() or not isinstance(changes, dict):
            raise ValueError('each option needs a name and a map of changes')
        for change, sides in changes.items():
            if not isinstance(sides, dict) or not {'after'} <= sides.keys() <= {'before', 'after'}:
                raise ValueError(f'{option}/{change}: expected after and optional before')
            if 'before' in sides and change in seen_changes:
                raise ValueError(f'{change}: file a shared before only on its first option')
            seen_changes.add(change)
            for side in ('before', 'after'):
                if side not in sides:
                    continue
                url = sides[side]
                pin = IMAGE.fullmatch(url) if isinstance(url, str) else None
                if not pin or pin.groups() != (a.ticket, change):
                    raise ValueError(f'{option}/{change}: {side} must be a pinned image for this ticket and change')
                evidence.append(url)
    if not 1 <= len(evidence) <= 16 or len(set(evidence)) != len(evidence):
        raise ValueError('design needs 1 to 16 distinct pinned images')
    reviewed = []
    for line in a.report.read_text(encoding='utf-8').splitlines():
        if line.startswith('Image: '):
            url = line[len('Image: '):]
            pin = IMAGE.fullmatch(url)
            if pin and pin[1] == a.ticket:
                reviewed.append(url)
    if evidence != reviewed:
        raise ValueError('draft images must match the reviewed Image: lines for this ticket in order')
    return dict(draft, ticket=a.ticket, kind='design', options=list(options), evidence=evidence,
                recommendation=recommendation, supersedes=a.supersedes)


def file_question(a):
    check_owner_names([a.report])
    proposal = load_proposal(a)

    def matches(record):
        return all(record.get(key) == value for key, value in proposal.items())

    create = ['question', 'new', '--ticket', a.ticket, '--kind', 'design',
              '--title', proposal['title'], '--ask', proposal['ask']]
    for option in proposal['options']:
        create.extend(('--option', option))
    create.extend(('--design-options', json.dumps(proposal['design_options'])))
    for url in proposal['evidence']:
        create.extend(('--evidence', url))
    for key in ('recommendation', 'supersedes'):
        if proposal[key] is not None:
            create.extend(('--' + key, proposal[key]))
    _, question_id = ask.file_or_reuse(a.ticket, create, matches=matches)
    record = ask.docket('question', 'show', question_id)
    if not matches(record) or record.get('id') != question_id or record.get('status') != 'open':
        raise ValueError(f'{question_id}: could not confirm the matching design question is open')
    return {'ticket': a.ticket, 'id': question_id, 'status': 'open'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticket')
    parser.add_argument('--draft', required=True, type=Path)
    parser.add_argument('--report', required=True, type=Path)
    parser.add_argument('--supersedes')
    a = parser.parse_args()
    try:
        print(json.dumps(file_question(a)))
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError) as exc:
        print(f'refused: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
