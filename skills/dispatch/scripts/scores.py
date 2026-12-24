#!/usr/bin/env python3
"""Compare recent retired builds in the current checkout's builds/*/loop.md."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

SCRIPTS = str(Path(__file__).resolve().parent)
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import loop_record


def read_build(path, sources):
    text = path.read_text(encoding='utf-8')
    stages = loop_record.build_stages(text)
    if loop_record.current_stage(stages) != 'end':
        return None
    closed_at = stages[-1].get('at')
    if not isinstance(closed_at, str) or not closed_at:
        raise ValueError('end stage is missing its timestamp')
    fields = loop_record.fields(text)
    harness = fields.get('Harness', 'self' if fields.get('Author') == 'coordinator' else 'unknown')
    model = fields.get('Model', '—')
    if 'Scores' in fields:
        scores = json.loads(fields['Scores'])
        if not isinstance(scores, dict):
            raise ValueError('Scores must be a JSON object')
    else:
        scores = loop_record.measure_scores(text, stages, sources)
    return closed_at, path.parent.name, harness, model, scores


def average(values, size, *, rate):
    if not values:
        return '—'
    mean = sum(values) / len(values)
    display = f'{mean:.1%}' if rate else f'{mean:.1f}'
    return display if len(values) == size else f'{display} ({len(values)}/{size})'


def report(paths, sources, benchmark, limit):
    builds = []
    for path in paths:
        try:
            build = read_build(path, sources)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f'skipping {path}: {exc}', file=sys.stderr)
            continue
        if build is not None:
            builds.append(build)
    recent = sorted(builds, key=lambda build: build[:2])[-limit:]
    groups = defaultdict(list)
    for _, _, harness, model, scores in recent:
        groups[harness, model].append(scores)

    metrics = benchmark['scorers']
    print(f"{benchmark['name']} ({benchmark['worker']}): {len(recent)} of {limit} requested builds")
    print('Grouped by final recorded harness and model. Means exclude missing scores; (n/N) shows coverage.')
    headers = ['Harness', 'Model', 'Builds', *metrics]
    print(row(headers))
    print(row(['---'] * len(headers)))
    for (harness, model), scores in sorted(groups.items()):
        cells = []
        for name in metrics:
            rate = sources[name] == 'first_publish_no_fix'
            values = [s.get(name) for s in scores]
            if rate:
                valid = [v for v in values if type(v) is bool]
            else:
                valid = [v for v in values if type(v) in (int, float) and 0 <= v < math.inf]
            cells.append(average(valid, len(scores), rate=rate))
        print(row([harness, model, str(len(scores)), *cells]))


def row(cells):
    return '| ' + ' | '.join(cells) + ' |'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--last', type=int, metavar='N', help='maximum retired builds (default: factory benchmark)')
    args = parser.parse_args()
    if args.last is not None and args.last < 1:
        parser.error('--last must be positive')
    try:
        sources, benchmark = loop_record.score_config()
        if benchmark is None:
            raise ValueError('factory has no build-score benchmark')
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')
    report(Path('builds').glob('*/loop.md'), sources, benchmark, args.last or benchmark['last'])


if __name__ == '__main__':
    main()
