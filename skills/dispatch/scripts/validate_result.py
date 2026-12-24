#!/usr/bin/env python3
"""Validate a factory runner result or answerer packet and print its JSON record."""
import argparse
import json
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'scripts'))
from check_factory import parse_frontmatter, parse_yaml_mapping

FULL_SHA = re.compile(r'[0-9a-fA-F]{40}')
DOCKET_QUESTION_ID = re.compile(r'[a-z][a-z0-9_]*-q-[0-9a-fA-F]{16}')
DOCKET_STEP_ID = re.compile(r'[a-z][a-z0-9_]*-s-[0-9a-fA-F]{16}')
SEVERITIES = ('critical', 'important', 'minor')
AXES = ('standards', 'spec', 'risk', 'ux')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text_field(record, field, label=''):
    value = record.get(field)
    require(isinstance(value, str) and value.strip(), f'{label}{field} must be a non-empty string')
    return value


def read_verdict(text, expected_head):
    data = parse_frontmatter(text)
    verdict = data.get('verdict')
    require(verdict in ('pass', 'findings', 'sent-back'), 'verdict must be pass, findings or sent-back')
    text_field(data, 'ticket')
    number = data.get('round')
    require(type(number) is int and number > 0, 'round must be a positive integer')
    for field in ('head', 'base'):
        value = text_field(data, field)
        require(FULL_SHA.fullmatch(value), f'{field} must be a full 40-hex SHA')
    if expected_head is not None:
        require(FULL_SHA.fullmatch(expected_head), '--head must be a full 40-hex SHA')
        require(data['head'].lower() == expected_head.lower(), 'stale verdict: head does not match --head')

    reviewer = data.get('reviewer')
    require(isinstance(reviewer, dict), 'reviewer must be a mapping')
    for field in ('worker', 'harness', 'model', 'terminal'):
        text_field(reviewer, field, 'reviewer.')
    if verdict == 'sent-back':
        reasons = data.get('reasons')
        require(isinstance(reasons, list) and reasons
                and all(reason in ('checks-failed', 'conflicts') for reason in reasons),
                'sent-back reasons must list checks-failed or conflicts')
    else:
        require('reasons' not in data, 'reasons are only allowed on sent-back verdicts')

    findings = data.get('findings', [])
    require(isinstance(findings, list), 'findings must be a list')
    for i, finding in enumerate(findings):
        label = f'findings[{i}]'
        require(isinstance(finding, dict), f'{label} must be a mapping')
        require(finding.get('severity') in SEVERITIES, f'{label}.severity must be critical, important or minor')
        require(finding.get('axis') in AXES, f'{label}.axis must be standards, spec, risk or ux')
        for field in ('where', 'what', 'fix'):
            text_field(finding, field, label + '.')
    blocking = any(finding['severity'] != 'minor' for finding in findings)
    if verdict == 'findings':
        require(blocking, 'findings verdict needs at least one critical or important finding')
    elif verdict == 'pass':
        require(not blocking, 'pass verdict may carry only minor findings')
    return data


def unique_object(pairs):
    data = {}
    for key, value in pairs:
        require(key not in data, f'duplicate JSON key {key!r}')
        data[key] = value
    return data


def reject_constant(value):
    raise ValueError(f'invalid JSON constant {value}')


def runner_states():
    """Read declared states; the runner separately owns recovery transition guards."""
    path = REPO / 'factory' / 'factory.yaml'
    runner = parse_yaml_mapping(path.read_text(encoding='utf-8')).get('x-runner')
    label = f'{path}: x-runner'
    require(isinstance(runner, dict), f'{label} must be a mapping')
    initial = text_field(runner, 'initial', label + '.')
    stages, interrupts = runner.get('stages'), runner.get('interrupts')
    require(isinstance(stages, dict) and isinstance(interrupts, dict),
            f'{label} stages and interrupts must be mappings')
    states = {initial, *interrupts}
    for group in [runner.get('end_states'), *stages.values()]:
        require(isinstance(group, list) and all(isinstance(state, str) for state in group),
                f'{label} stage and end states must be lists of names')
        states.update(group)
    return states


def read_recovery(text):
    data = json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)
    require(isinstance(data, dict), 'recovery result must be a JSON object')
    outcome = data.get('outcome')
    require(outcome in ('resume', 'owner', 'abandon'), 'outcome must be resume, owner or abandon')
    text_field(data, 'reason')
    text_field(data, 'evidence')
    if outcome == 'resume':
        require(text_field(data, 'resume_at') in runner_states(), 'resume_at must name a runner state')
    else:
        require('resume_at' not in data, 'resume_at is allowed for resume only')
    if outcome == 'owner':
        ask_id = text_field(data, 'waits_on')
        require(DOCKET_QUESTION_ID.fullmatch(ask_id) or DOCKET_STEP_ID.fullmatch(ask_id),
                'waits_on must be a Docket question or step ID (<prefix>-q/s-<16 hex digits>)')
    return data


def read_answerer(text):
    data = json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)
    require(isinstance(data, dict), 'answerer result must be a JSON object')
    outcome = data.get('outcome')
    require(outcome in ('answered', 'owner'), 'outcome must be answered or owner')
    fields = ('answer', 'citation') if outcome == 'answered' else ('question_id',)
    for field in fields:
        text_field(data, field)
    if outcome == 'owner':
        require(DOCKET_QUESTION_ID.fullmatch(data['question_id']),
                'question_id must be a Docket question ID (<prefix>-q-<16 hex digits>)')
    extra = data.keys() - {'outcome', *fields}
    require(not extra, f'unexpected field(s) for {outcome}: {", ".join(map(repr, sorted(extra)))}')
    return data


def read_answerer_packet(text):
    data = json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)
    require(isinstance(data, dict), 'answerer packet must be a JSON object')
    target = data.get('relay_target')
    require(isinstance(target, dict), 'relay_target must be a JSON object')
    text_field(target, 'address', 'relay_target.')
    cwd = text_field(target, 'cwd', 'relay_target.')
    require('\0' not in cwd and Path(cwd).is_absolute(), 'relay_target.cwd must be an absolute path')
    for field in ('pid', 'created_ms'):
        value = target.get(field)
        require(type(value) is int and value > 0, f'relay_target.{field} must be a positive integer')
    extra = target.keys() - {'address', 'cwd', 'pid', 'created_ms'}
    require(not extra, f'relay_target has unexpected field(s): {", ".join(map(repr, sorted(extra)))}')
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    kinds = parser.add_subparsers(dest='kind', required=True)
    verdict = kinds.add_parser('verdict', help='read Markdown verdict front matter')
    verdict.add_argument('file', type=Path)
    verdict.add_argument('--head', help='require this exact branch head')
    recovery = kinds.add_parser('recovery', help='read a JSON recovery record')
    recovery.add_argument('file', type=Path)
    answerer = kinds.add_parser('answerer', help='read a JSON answerer record')
    answerer.add_argument('file', type=Path)
    packet = kinds.add_parser('answerer-packet', help='read a JSON answerer packet')
    packet.add_argument('file', type=Path)
    args = parser.parse_args()
    try:
        text = args.file.read_text(encoding='utf-8')
        if args.kind == 'verdict':
            data = read_verdict(text, args.head)
        elif args.kind == 'recovery':
            data = read_recovery(text)
        elif args.kind == 'answerer':
            data = read_answerer(text)
        else:
            data = read_answerer_packet(text)
    except (OSError, ValueError) as exc:
        print(f'{args.file}: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(data))


if __name__ == '__main__':
    sys.exit(main())
