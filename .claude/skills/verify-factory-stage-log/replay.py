#!/usr/bin/env python3
"""Replay a path from the model against the real launch.factory_step and
loop_record.record_stage, with docket and hc faked and the loop record in a temp
folder. Nothing in the repo is touched.

  replay.py prepare launch publish published approved publish published

Each word is a procedure name from FACTORY_STEPS. Two extra words:
  FAIL           the next stage-log write fails (a docket timeout)
  hand:<stage>   the coordinator runs the printed loop_record.py stage command"""
import json
import os
from pathlib import Path
import sys
import tempfile

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'skills' / 'dispatch' / 'scripts'))

import launch  # noqa: E402
import loop_record  # noqa: E402

TICKET = 'sk-replay'


def main(steps):
    if not steps:
        sys.exit(__doc__)
    os.environ['HC_TERMINAL_ID'] = 't1'
    with tempfile.TemporaryDirectory() as folder:
        loop = Path(folder) / 'loop.md'
        loop.write_text(f'# Loop: {TICKET}\n\n- Tickets: {TICKET}\n')
        docket = {'stage': None, 'fail': False}

        def fake_docket(*args):
            if args[:3] == ('doc', 'path', 'loop'):
                if docket['fail']:
                    docket['fail'] = False
                    raise ValueError('docket doc failed: timeout')
                return f'{loop}\n'
            if args[0] == 'show':
                return json.dumps({'stage': docket['stage']})
            if args[0] == 'stage':
                docket['stage'] = args[2]
                return ''
            raise AssertionError(args)

        def entries():
            return loop_record.parse_stage_log(loop.read_text())

        def shown(new):
            return ', '.join(f"{e['from']} -> {e['to']} ({e['graph']})"
                             for e in new if e['kind'] == 'stage') or 'nothing logged'

        loop_record._docket = fake_docket
        loop_record.check_coordinator = lambda address: None
        launch.document = lambda ticket, kind: loop
        for step in steps:
            if step == 'FAIL':
                docket['fail'] = True
                continue
            before = len(entries())
            if step.startswith('hand:'):
                loop_record.record_stage(TICKET, step[5:], reason='replay', evidence='replay', foreman='t1')
            elif step == 'publish skip review' or any(step == key[0] for key in launch.FACTORY_STEPS):
                skip_review = step == 'publish skip review'
                launch.factory_step(TICKET, 'publish' if skip_review else step,
                                    reason='replay', evidence='replay', skip_review=skip_review)
                launch.report_unlogged()  # each procedure is its own process: its recovery prints now
            else:
                sys.exit(f'replay: {step!r} is not a procedure in FACTORY_STEPS')
            print(f'{step:<20} {shown(entries()[before:])}')
        print(f"last logged stage: {loop_record.current_stage(entries())}; docket stage: {docket['stage']}")


if __name__ == '__main__':
    main(sys.argv[1:])
