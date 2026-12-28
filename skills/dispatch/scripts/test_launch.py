from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from factory_fixture import use_test_models

SCRIPT = Path(__file__).resolve().with_name('launch.py')


NONE = 'None: nothing a user sees changes.'
SPECIFIED = 'Specified: the owner described the look'
# docket-lqi.16, with fixture IDs. Go is inherited; the listed dependency is closed.
CLAIM = dict(id='demo-1', pickup='building', status='in_progress', stale_claim=True)
HOLD = dict(reason='waiting for launcher', waits_on='sk-etu', by='t1fx')
PROPOSAL = 'a' * 64
# Anthropic's out-of-credit refusal as Pi shows it (see test_model_fallback.CREDIT_ERROR), wrapped at 96 columns.
CREDIT_ERROR = ('Error: 400 {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance '
                'is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase '
                'credits."},"request_id":"req_011CWq9Xb7r4fGhNnYyZ1aBc"}')
GPT_LISTING = ('provider model context\nanthropic claude-haiku-5-5 1M\nanthropic claude-sonnet-5-5 1M\n'
               'anthropic claude-opus-5-5 1M\nopenai-codex gpt-6-luna 272K\nopenai-codex gpt-6.2-sol 500K\n'
               'openai-codex gpt-6.3-astra 272K')
FABLE_LISTING = ('provider model context\nanthropic claude-fable-5 1M\nanthropic claude-fable-5-1 1M\n'
                 'anthropic claude-fable-5-2 1M\nanthropic claude-sonnet-5-5 1M\n'
                 'openai-codex gpt-6.3-astra 128K\nanthropic claude-opus-5-5 1M')
LINE = f'demo-1 demo-q-1 {PROPOSAL} Keep colour'
IMAGE = f'https://github.com/test/demo/blob/{"b" * 40}/demo-1/badge/view.png?raw=true'
QUESTION = dict(id='demo-q-1', ticket='demo-1', kind='design', status='answered',
                answer={'pick': ['Keep colour']}, design_approved=True, proposal=PROPOSAL,
                approved_option='Keep colour', options=['Keep colour'], evidence=[IMAGE],
                design_options={'Keep colour': {'badge': [IMAGE]}})


REAL_AGY_QUOTA_SCREEN = (
    '● Edited 1 file (test_recheck.py) (ctrl+o to expand)\n'
    '\n'
    "⚠ You've reached your Google AI Ultra quota limit. Resets 3:32 PM.\n"
    'Upgrade your plan:\n'
    'https://antigravity.google/g1-upgrade?utm_campaign=argon_cli_limit\n'
    'Error ID: 5121387a-b7e7-4cbf-a525-6eec966a3026-47\n'
    '\n'
    '────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────\n'
    '> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)\n'
    '────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────\n'
    'Antigravity CLI  quota limit reached\n'
    'Quota limit reached  (Google AI Ultra)\n'
    '\n'
    '> Upgrade your plan\n'
    '  Higher rate limits and faster quota refreshes\n'
    '  Add AI credits\n'
    '  Purchase top-up credits in your browser\n'
    '  Switch model\n'
    '  Continue with another available model (/model)\n'
    '  Not now\n'
    '  Wait until quota resets 3:32 PM\n'
    '\n'
    'Keyboard: ↑/↓ Navigate  enter Select  esc Close\n'
    '\n'
    '                                                                                                     auto · Gemini 4 Carbon · medium\n'
)


class LaunchTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / 'ticket repo'
        self.tree = self.root / 'ticket repo-worktrees' / 'demo-1-build'
        self.docs = self.repo / 'builds/demo-1'
        self.brief = self.docs / 'brief.md'
        self.loop = self.docs / 'loop.md'
        self.log = self.root / 'calls'
        self.log.touch()
        self.env = dict(os.environ, PATH=f'{self.root}:{os.environ["PATH"]}',
                        HOME=str(self.root), XDG_CONFIG_HOME=temp.name, XDG_DATA_HOME=temp.name,
                        XDG_STATE_HOME=str(self.root/'state'), DISPATCH_SWITCH_WAIT='0',
                        LOG=str(self.log), HC_TERMINAL_ID='t75', STAGES=str(self.root/'stages.json'))
        # Each test edits its own copy of the factory; the real one is never touched.
        self.factory = self.root / 'factory'
        shutil.copytree(SCRIPT.parents[3] / 'factory', self.factory)
        use_test_models(self.factory)
        self.env['DISPATCH_FACTORY_DIR'] = str(self.factory)
        self.git('init', '-q', '-b', 'main', self.repo, cwd=self.root)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'base', '--allow-empty')
        for name in ('hc', 'docket', 'pi', 'gh', 'agy', 'claude', 'codex'):
            stub = self.root / name
            stub.write_text(f'#!{sys.executable}\n' + '''
import json, os, signal, sys
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]

def loop_doc(path, ticket):
    # docket's loop states from the record: Author coordinator; else round (Round HEAD) and launched (Launch or Terminal).
    import re
    text = path.read_text()
    found = dict(re.findall(r'^- ([\\w ]+): (.+)$', text, re.M))
    if found.get('Author') == 'coordinator':
        state = 'coordinator'
    else:
        state = ('round ' if 'Round HEAD' in found else '') + ('launched' if 'Launch' in found or 'Terminal' in found else 'prepared')
    data = dict(ticket=ticket, tickets=found.get('Tickets', '').split(), state=state,
                design=re.findall(r'^- Design: (.*)$', text, re.M),
                fix_rounds=int(found['Fix rounds']) if 'Fix rounds' in found else None)
    for label in ('Build name', 'Worktree', 'Branch', 'Base SHA', 'Coordinator', 'Author', 'Model', 'Brief',
                  'Report', 'Round HEAD', 'Previous terminal', 'Terminal', 'Retiring design tip'):
        data[label.lower().replace(' ', '_')] = found.get(label)
    return data
with open(os.environ['LOG'], 'a') as log:
    print(json.dumps([name, *args]), file=log)
if os.getenv('CHECK_LOCK') and (args[0] in ('capacity', 'ready', 'run', '--list-models')
                                or args[:2] in (['get','t75'], ['ls','--all'])):
    import fcntl
    with open('.git/dispatch-ask.lock', 'a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            pass
        else:
            sys.exit('not locked')
if name == 'hc' and args == ['get',os.environ['HC_TERMINAL_ID'],'--json']:
    print(json.dumps(dict(labels=json.loads(os.getenv('OWN', '{"role":"coordinator"}')),
                          address=os.environ['HC_TERMINAL_ID'], state='live')))
elif name == 'docket' and args[:1] == ['stage']:
    if os.getenv('STAGE_FAIL'):
        sys.exit(2)
    failure = os.getenv('DESIGN_STAGE_FAILURE') if args[2] == 'design' else None
    if failure:
        calls = Path(os.environ['LOG']).read_text().splitlines()
        attempt = calls.count(json.dumps([name, *args]))
        if failure == 'always' or (failure in ('once', 'after-retry') and attempt == 1):
            sys.exit(f'error: stage refusal {attempt}\\n  stage lock is busy\\nTry: docket stage --help')
    stages = json.loads(Path(os.environ['STAGES']).read_text()) if Path(os.environ['STAGES']).exists() else {}
    stages[args[1]] = 'build' if failure == 'changed' else args[2]
    Path(os.environ['STAGES']).write_text(json.dumps(stages))
    if failure in ('after-write', 'after-retry', 'changed'):
        sys.exit('error: stage command exited after writing\\nTry: docket stage --help')
elif name == 'hc' and args[0] == 'get' and 'DETAILS' in os.environ:
    details = json.loads(os.environ['DETAILS'])
    if args[1] not in details:
        sys.exit(3)
    print(json.dumps(details[args[1]]))
elif name == 'hc' and args == ['get','t3','--json']:
    print(json.dumps(dict(labels=dict(role='coordinator',scope=os.environ['PEER']))))
elif name == 'hc' and args == ['ls','--label','role=coordinator','--json']:
    print(json.dumps(dict(terminals=[dict(address='t3',state='live',cwd=os.getcwd())] if os.getenv('PEER') else [])))
elif name == 'docket' and args == ['ls','--json']:
    print(json.dumps([dict(id='demo-a',type='epic',parent=None), dict(id='demo-b',type='epic',parent=None),
                      dict(id='demo-nested',type='epic',parent='demo-a'),
                      dict(id='demo-1',type='task',parent=os.getenv('PARENT','demo-nested')),
                      dict(id='demo-2',type='task',parent='demo-b')]))
elif name == 'pi' and args[0] == '--list-models':
    print(os.getenv('MODELS', f'provider model context\\n{args[-1]} example 128K'))
elif name == 'agy' and args == ['models']:
    print(os.getenv('AGY_MODELS', 'gemini-4-neon-medium          Gemini 4 Neon (Medium)\\ngemini-4-neon-low             Gemini 4 Neon (Low)'))
elif name == 'codex' and args[:2] == ['debug', 'models']:
    print(json.dumps({'models': [dict(slug=slug, visibility='list') for slug in os.getenv('CODEX_MODELS', 'gpt-6-luna,gpt-6.2-sol').split(',')]}))
elif name == 'codex' and args[-1:] == ['app-server']:
    # A fake of Codex's hooks/list: the house hook from -c hooks.PreToolUse is listed as a session-flag hook and is
    # trusted only when -c hooks.state carries its current hash. CODEX_NO_HOOKS=1 lists no hooks.
    import re
    flags = ' '.join(args[:-1])
    command = re.search(r'command="([^"]+)"', flags)
    trusted = re.search(r'trusted_hash="([^"]+)"', flags)
    hash_ = 'sha256:fake-house-hook'
    for line in sys.stdin:
        message = json.loads(line)
        if message.get('method') != 'hooks/list':
            if 'id' in message:
                print(json.dumps(dict(jsonrpc='2.0', id=message['id'], result={})), flush=True)
            continue
        hooks = [] if os.getenv('CODEX_NO_HOOKS') or not command else [dict(
            command=command.group(1), source='sessionFlags', currentHash=hash_, matcher='^(Bash|apply_patch)$',
            trustStatus='modified' if os.getenv('CODEX_UNTRUSTED') else 'trusted' if trusted and trusted.group(1) == hash_ else 'untrusted')]
        listed = dict(cwd=message['params']['cwds'][0], hooks=hooks, warnings=[], errors=[])
        print(json.dumps(dict(jsonrpc='2.0', id=message['id'], result=dict(data=[listed]))), flush=True)
elif name == 'docket' and args == ['branch', '--json']:
    if 'BRANCHES' not in os.environ:
        print("error: unknown command 'branch'. Did you mean 'docket graph'?", file=sys.stderr)
        sys.exit(2)
    if os.getcwd() == os.getenv('OTHER'):
        print('{"work_branch":"integration","default_branch":"main"}')
    else:
        print(os.environ['BRANCHES'])
elif name == 'docket' and args[:3] == ['doc', 'show', 'loop'] and args[4:] == ['--json'] and os.getenv('DOCKET_LOOP'):
    print(json.dumps(loop_doc(Path.cwd() / 'builds' / args[3] / 'loop.md', args[3])))
elif name == 'docket' and args[:3] == ['doc', 'show', 'loop'] and args[4:] == ['--json']:
    if 'LOOP' not in os.environ:
        print('error: unknown command show', file=sys.stderr)
        sys.exit(2)
    print(os.environ['LOOP'])
elif name == 'docket' and args[:2] == ['doc', 'path']:
    kind, ticket = args[2:4]
    assert args[4:] == ([] if kind == 'loop' else ['--next'])
    docs = Path.cwd() / 'builds' / ticket
    suffix = '-r2' if '--next' in args and (docs/'report.md').exists() else ''
    print(docs / (kind + os.getenv(kind.upper() + '_SUFFIX', suffix) + '.md'))
elif name == 'hc' and args[0] == 'ls':
    rows = []
    if any(arg.startswith('docket.launch=') for arg in args):
        if Path('observed-launch').exists():
            observed = json.loads(Path('observed-launch').read_text())
            if f'docket.launch={observed["labels"]["docket.launch"]}' in args:
                rows.append(observed)
    elif '--label' in args:
        if os.getenv('ISSUE_CHAT') and ('ticket=demo-1' in args or 'role=issue-chat' in args):
            rows.append({'state':'live', 'address':'t6'})
        if os.getenv('LIVE') and 'ticket=demo-1' in args:
            rows.extend(json.loads(os.environ['TERMINALS']))
        if args[args.index('--label') + 1] == os.getenv('LABEL'):
            rows.append({'state':'live', 'name':'other', 'address':'t8'})
    elif os.getenv('TERMINALS'):
        rows = json.loads(os.environ['TERMINALS'])
    elif os.getenv('NAME'):
        rows.append({'state':'finished', 'name':os.environ['NAME']})
    print(json.dumps({'terminals':rows}))
elif name == 'docket' and args[:2] == ['pull', 'verify-design']:
    if 'VERIFY' not in os.environ:
        print('error: unknown command verify-design', file=sys.stderr)
        sys.exit(2)
    print(os.environ['VERIFY'])
    sys.exit(int(os.environ['VERIFY_EXIT']))
elif name == 'docket' and args == ['question', 'show', 'demo-q-1', '--json']:
    print(os.environ['QUESTION'])
    sys.exit(int(os.getenv('QUESTION_EXIT', '0')))
elif name == 'docket' and args == ['question', 'show', 'demo-q-2', '--json']:
    print(os.environ['SECOND'])
elif name == 'docket' and args[0] == 'show' and args[2:] == ['--json']:
    labels = ['design'] if args[1] in os.getenv('MARKED', '').split() else []
    specified = args[1] in os.getenv('SPECIFIED', '').split()
    stages = json.loads(Path(os.environ['STAGES']).read_text()) if Path(os.environ['STAGES']).exists() else {}
    status = json.loads(os.getenv('TICKET_STATUSES', '{}')).get(args[1], 'in_progress')
    print(json.dumps(dict(id=args[1], labels=labels, body=os.getenv('NOTES',''), status=status, parent='demo-epic',
                          visual='specified' if specified else 'yes' if labels else 'no',
                          visual_quote='Align left.\\nKeep it blue.' if specified else None,
                          go=None, blocked_by=['demo-2'], **({'stage': stages[args[1]]} if args[1] in stages else {}))))
elif name == 'docket' and args == ['slot', '--help']:
    if os.getenv('FAIL_RELEASE_PROBE') and Path('self-slot-taken').exists():
        sys.exit(1)
    sys.exit(int(os.getenv('SLOT_HELP_EXIT', '0' if os.getenv('SLOT') else '2')))
elif name == 'docket' and args[:2] == ['slot', 'redeem']:
    if os.getenv('REDEEM_ERROR'):
        print(os.environ['REDEEM_ERROR'], file=sys.stderr)
        sys.exit(2)
    _, _, ticket, job, identity, *options = args
    path = Path('granted-capacity')
    capacity = json.loads(path.read_text() if path.exists() else os.environ['CAPACITY'])
    grant, = [g for g in capacity['granted'] if g['ticket'] == ticket]
    assert job == grant['job'] and identity == str(grant['id'])
    pin = dict(grant.get('admission', {}))
    if '--self' in options and os.getenv('FAIL_RELEASE_PROBE'):
        Path('self-slot-taken').touch()
    if os.getenv('EDIT_DESIGN_ON_REDEEM'):
        fills = Path(os.environ['EDIT_DESIGN_ON_REDEEM'])
        fills.write_text(fills.read_text().replace('None: nothing a user sees changes.', 'Design round: mockups only'))
    if os.getenv('REFRESHED_TIP'):
        pin['tip'] = os.environ['REFRESHED_TIP']
    launch = dict(ticket=ticket, project='demo', job=job, id=grant['id'])
    if pin:
        launch['admission'] = pin
    try:
        with Path('checked-launch').open('x') as lock:
            json.dump(dict(launch=launch, self='--self' in options), lock)
    except FileExistsError:
        print('grant already consumed', file=sys.stderr)
        sys.exit(2)
    if os.getenv('KILL_AT') == 'redeem':
        os.kill(os.getppid(), signal.SIGKILL)
    if 'REDEEM_REPLY' in os.environ:
        print(os.environ['REDEEM_REPLY'])
    elif '--self' in options:
        print(json.dumps(dict(launch, job='self', state='running')))
    else:
        print(json.dumps(dict(ticket=ticket, job=job, state='launching', launch=launch)))
elif name == 'docket' and args[:1] == ['slot']:
    print(os.getenv('SLOT_REPLY', '{"state":"granted"}'))
    print(os.getenv('SLOT_ERR', ''), end='', file=sys.stderr)
    if args[1:2] == ['ask'] and 'GRANT_AFTER_ASK' in os.environ:
        Path('granted-capacity').write_text(os.environ['GRANT_AFTER_ASK'])
    code = int(os.getenv('SLOT_EXIT', '0'))
    if not code and args[1] in ('launch-failed', 'release'):
        Path('checked-launch').unlink(missing_ok=True)
    sys.exit(code)
elif name == 'docket' and args == ['capacity', '--json']:
    path = Path('granted-capacity')
    capacity = json.loads(path.read_text() if path.exists() else os.getenv('CAPACITY', '{"running":0,"next":["demo-1"]}'))
    if Path('checked-launch').exists():
        checked = json.loads(Path('checked-launch').read_text())
        capacity['granted'] = []
        if checked['self']:
            capacity['ids'] = ['demo-1']
        elif not Path('observed-launch').exists():
            capacity['launching'] = [checked['launch']]
    print(json.dumps(capacity))
elif name == 'docket' and args[:3] == ['ready', '--go', '--scope']:
    assert args[4:] == ['--json']
    parent = os.getenv('PARENT', 'demo-nested')
    root = 'demo-a' if parent == 'demo-nested' else parent
    include = root != os.getenv('PEER') if args[3] == 'repo' else root == args[3]
    print(json.dumps([dict(id='demo-1',parent=parent,pickup='unclaimed')] if include else []))
elif name == 'docket' and args == ['ready', '--go', '--json']:
    print(os.getenv('READY', '[{"id":"demo-1","pickup":"unclaimed"}]'))
elif name == 'docket' and args == ['stalled', '--scope', 'demo-a', '--json']:
    print(json.dumps(dict(tickets=[dict(id='demo-1', accounted=dict(kind='unclaimed'))], skipped=[])))
elif name == 'docket' and args == ['stalled', '--json']:
    print(os.getenv('STALLED', '{"tickets":[],"skipped":[]}'))
elif name == 'docket' and args[0] == 'update':
    sys.exit(2 if args[1] == os.getenv('FAIL_CLAIM') else 0)
elif name == 'docket' and args == ['hold', '--list', '--json']:
    print(os.getenv('HOLDS', '{}'))
elif (name == 'hc' and args[0] == 'read' and Path('launched-pi').exists()
        and (args[-1] != 't9' or not {'SCREEN', 'SCREEN_SEQ', 'READ_SCREEN'} & set(os.environ))):
    # A new Pi terminal shows its launch model, pinned.
    provider, _, model = Path('launched-pi').read_text().rpartition('/')
    print(f'({provider or "test"}) {model} • medium\\n● Bifrost · pinned')
elif name == 'hc' and args == ['read', '--lines', '0', 't9']:
    if 'SCREEN_SEQ' in os.environ:
        seq = json.loads(os.environ['SCREEN_SEQ'])
        count = int(Path('reads').read_text()) if Path('reads').exists() else 0
        Path('reads').write_text(str(count + 1))
        print(seq[min(count, len(seq) - 1)])
    else:
        screen = Path('screen')
        print(screen.read_text() if screen.exists() else os.environ['SCREEN'])
elif name == 'hc' and args[0] == 'read':
    if 'READ_SCREEN' in os.environ:
        print(os.environ['READ_SCREEN'])
    else:
        sys.exit(3)
elif name == 'docket' and args[0] == 'hold':
    sys.exit(int(os.getenv('HOLD_ERROR','0')))
elif name == 'hc' and args[0] == 'keys':
    keys = args[2:]
    if keys and keys[0] == '--':
        keys = keys[1:]
    if 'AFTER_ESC' in os.environ and 'esc' in keys:
        Path('screen').write_text(os.environ['AFTER_ESC'])
    buf = Path('typed').read_text() if Path('typed').exists() else ''
    for key in keys:
        if key == 'space':
            buf += ' '
        elif key in ('esc', 'down'):
            pass
        elif key == 'enter':
            if 'SCREEN' in os.environ:
                if buf.startswith('/model '):
                    Path('screen').write_text(os.environ['AFTER_MODEL'])
                elif buf == '/bifrost pin':
                    Path('screen').write_text(os.environ['AFTER_PIN'])
            buf = ''
        elif len(key) == 1 and (key.islower() or key.isdigit() or key in '/-.'):
            buf += key
        elif len(key) == 7 and key.startswith('shift+') and key[6].islower():
            buf += key[6].upper()
        else:
            print(f'error: unknown key "{key}"', file=sys.stderr)
            sys.exit(6)
    Path('typed').write_text(buf)
elif name == 'hc' and args[0] == 'label':
    if os.getenv('LABEL_ERROR'):
        sys.exit(3)
    Path('launch-label').write_text(args[2].split('=')[1])
elif name == 'hc' and args[0] == 'send':
    if os.getenv('SEND_ERROR'):
        sys.exit(9)
    if Path('first-send').exists():  # A new Pi's own brief, not a later message.
        Path('first-send').unlink()
        sys.exit(0)
    Path('sent').touch()
    if os.getenv('KILL_AT') == 'send':
        row = json.loads(os.environ['TERMINALS'])[0]
        row.update(labels={'ticket':'demo-1','docket.launch': Path('launch-label').read_text()}, turn=5)
        Path('observed-launch').write_text(json.dumps(row))
        os.kill(os.getppid(), signal.SIGKILL)
    if not os.getenv('TRACK_REDEEM'):
        Path('checked-launch').unlink(missing_ok=True)
elif name == 'hc' and args[0] == 'wait' and os.getenv('LIVE'):
    Path('waited').touch()
elif name == 'hc' and args[0] == 'run':
    Path('launched-pi').unlink(missing_ok=True)
    Path('first-send').unlink(missing_ok=True)
    if 'pi' in args:
        Path('first-send').touch()
        Path('launched-pi').write_text(args[args.index('--model') + 1])
    if os.getenv('KILL_AT') == 'run':
        row = dict(address='t9', state='live', name=args[args.index('--name') + 1],
                   cwd=args[args.index('--cwd') + 1], status=dict(state='working'), turn=1,
                   labels={'ticket':'demo-1','docket.launch': next(a.split('=')[1] for a in args
                                                                if a.startswith('docket.launch='))})
        Path('observed-launch').write_text(json.dumps(row))
        os.kill(os.getppid(), signal.SIGKILL)
    if not os.getenv('TRACK_REDEEM'):
        Path('checked-launch').unlink(missing_ok=True)
    print(json.dumps({'address':os.getenv('ADDRESS','t9')}))
elif name == 'gh' and args[:2] == ['repo','view']:
    print('trunk')
elif name == 'hc' and args == ['get',os.getenv('ADDRESS','t9'),'--json']:
    if Path('observed-launch').exists():
        print(Path('observed-launch').read_text())
    elif os.getenv('LIVE'):
        status = os.environ['LIVE']
        if Path('sent').exists() and status == 'idle':
            status = 'working'
        print(json.dumps(dict(state='live', status=dict(state=status), turn=5 if Path('waited').exists() else 4)))
    else:
        print(os.getenv('GET', '{"state":"live","status":{"state":"working"},"turn":0}'))
else:
    sys.exit(3)
''')
            stub.chmod(0o755)

    def worker_body(self):
        return re.fullmatch(r'(?s)---\n.*?\n---\n(.*)', (self.factory/'workers/builder/worker.md').read_text())[1].strip()

    def prompt(self, brief):
        return f'{self.worker_body()}\n\nRead {brief} and do what it says.'

    def first_prompt(self):
        # A new Pi gets its brief as a message, after its model is pinned.
        sent, = [c for c in self.calls if c[:2] == ['hc', 'send']]
        return sent[-1]

    def git(self, *args, cwd=None):
        return subprocess.check_output(['git', *args], cwd=cwd or self.repo, text=True).strip()

    def set_builder(self, harness, model):
        path = self.factory / 'workers/builder/worker.md'
        text = re.sub(r'(?m)^  type: .*$', f'  type: {harness}', path.read_text(), count=1)
        path.write_text(re.sub(r'(?m)^  model: .*$', f'  model: {model}', text, count=1))

    def set_fallback(self, *specs):
        entries = ''.join(f"      - harness: {'agy' if s.startswith('agy:') else 'pi'}\n"
                          f"        model: {s.removeprefix('agy:')}\n" for s in specs)
        path = self.factory / 'factory.yaml'
        text = re.sub(r'(?ms)^    fallback:\n.*?(?=^    complexSlice:)', lambda _: '    fallback:\n' + entries,
                      path.read_text())
        path.write_text(text)

    def set_fix_rounds(self, count):
        self.loop.write_text(re.sub(r'^- Fix rounds: \d+$', f'- Fix rounds: {count}', self.loop.read_text(), flags=re.M))

    def cli(self, *args, code=0, cwd=None):
        result = subprocess.run([sys.executable, SCRIPT, *args], env=self.env, cwd=cwd or self.repo,
                                capture_output=True, text=True, timeout=10)
        self.calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        self.assertEqual(result.returncode, code, result.stderr)
        self.stdout, self.stderr = result.stdout, result.stderr
        return result.stdout.strip() if not code else result.stderr

    def test_worker_launches_reviewer_as_caller_child(self):
        packet = self.root / 'review packet.md'
        packet.write_text('Packet evidence\n' * 10000)
        receipt = json.loads(self.cli('worker', 'reviewer', 'sk-x', '--round', '2', '--packet', packet))
        self.assertEqual(receipt, dict(address='t9', worker='reviewer', harness='pi',
                                       model='anthropic/claude-opus-5-5', round=2, timeout_seconds=1800))
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[:-1], ['hc', 'run', '--bg', '--json', '--parent', 't75', '--cwd', str(self.repo),
                                    '--label', 'ticket=sk-x', '--label', 'runner.worker=reviewer',
                                    '--label', 'runner.round=2', '--', 'env', 'pi', '--model',
                                    'anthropic/claude-opus-5-5', '--thinking', 'high', '-e',
                                    str(SCRIPT.parents[3]/'pi/house-guard/index.ts')])
        body = (self.factory/'workers/reviewer/worker.md').read_text().split('---\n', 2)[2].strip()
        self.assertEqual(run[-1], f'{body}\n\nRead the runner packet at {json.dumps(str(packet))} and do what it says.')
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_scratch_worker_adds_the_scratch_label(self):
        self.cli('worker', 'reviewer', 'sk-x', '--scratch')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        options = run[:run.index('--')]
        self.assertIn(('--label', 'scratch=1'), list(zip(options, options[1:])))

    def test_worker_model_edit_changes_only_model_argv(self):
        self.cli('worker', 'reviewer', 'sk-x')
        first, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.log.write_text('')
        worker = self.factory/'workers/reviewer/worker.md'
        worker.write_text(worker.read_text().replace('model: anthropic/claude-opus-5-5',
                                                    'model: openai-codex/gpt-6.3-astra'))
        self.cli('worker', 'reviewer', 'sk-x')
        second, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(second, ['openai-codex/gpt-6.3-astra' if arg == 'anthropic/claude-opus-5-5'
                                  else arg for arg in first])

    def test_each_registered_worker_starts_with_its_tier(self):
        for worker, model in (
            ('reviewer', 'anthropic/claude-opus-5-5'), ('briefer', 'anthropic/claude-opus-5-5'),
            ('writer', 'anthropic/claude-haiku-5-5'), ('answerer', 'anthropic/claude-opus-5-5'),
            ('recovery', 'anthropic/claude-opus-5-5'), ('follow-up', 'anthropic/claude-opus-5-5'),
            ('presenter', 'anthropic/claude-haiku-5-5'),
        ):
            with self.subTest(worker=worker):
                self.log.write_text('')
                receipt = json.loads(self.cli('worker', worker, 'sk-x'))
                run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
                self.assertIn(f'runner.worker={worker}', run)
                self.assertIn('runner.round=1', run)
                self.assertEqual(run[run.index('--model') + 1], model)
                self.assertEqual(receipt['worker'], worker)

    def test_limited_reviewer_uses_complex_fallback_and_keeps_reasoning_level(self):
        state = self.root/'state/dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({'anthropic/claude-opus-5-5': {'until': None}}))
        self.env['MODELS'] = GPT_LISTING
        receipt = json.loads(self.cli('worker', 'reviewer', 'sk-x'))
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.3-astra')
        self.assertEqual(run[run.index('--thinking') + 1], 'high')
        self.assertEqual(receipt['model'], 'openai-codex/gpt-6.3-astra')

    def set_writer_to_agy(self):
        worker = self.factory/'workers/writer/worker.md'
        worker.write_text(worker.read_text().replace('type: pi', 'type: agy').replace(
            'model: anthropic/claude-haiku-5-5', 'model: gemini-4-carbon-medium'))

    def test_agy_worker_launch_installs_guard_and_uses_configured_effort(self):
        self.set_writer_to_agy()
        receipt = json.loads(self.cli('worker', 'writer', 'sk-x'))
        self.assertEqual(receipt['harness'], 'agy')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('agy') + 3:-1], ['--model', 'gemini-4-carbon-medium',
                                                       '--effort', 'medium', '--dangerously-skip-permissions', '-i'])
        hooks = json.loads((self.repo/'.agents/hooks.json').read_text())
        command = hooks['house-guard']['PreToolUse'][0]['hooks'][0]['command']
        self.assertEqual(command, str(SCRIPT.parents[3]/'pi/house-guard/agy-hook.py'))

    def test_claude_worker_launch_uses_auto_mode_and_configured_effort(self):
        worker = self.factory/'workers/writer/worker.md'
        worker.write_text(worker.read_text().replace('type: pi', 'type: claude').replace(
            'model: anthropic/claude-haiku-5-5', 'model: claude-haiku-5-5'))
        receipt = json.loads(self.cli('worker', 'writer', 'sk-x'))
        self.assertEqual(receipt['harness'], 'claude')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('claude'):-1], ['claude', '--model', 'claude-haiku-5-5',
                                                       '--permission-mode', 'auto', '--autocompact', '150000',
                                   '--effort', 'medium'])
        self.assertFalse((self.repo/'.agents/hooks.json').exists())

    def test_worker_refuses_to_overwrite_local_agy_hooks(self):
        self.set_writer_to_agy()
        hooks = self.repo/'.agents/hooks.json'
        hooks.parent.mkdir()
        hooks.write_text('{"existing": true}\n')
        error = self.cli('worker', 'writer', 'sk-x', code=2)
        self.assertIn('existing', error)
        self.assertEqual(hooks.read_text(), '{"existing": true}\n')
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def prepare(self, *args, branch='feat/demo-1-launch', **kwargs):
        return self.cli('prepare', 'demo-1', '--name', 'demo-1-build', '--branch', branch, *args, **kwargs)

    def test_prepare_uses_full_build_name_for_git_worktree(self):
        for ticket, name in (
            ('sk-xr6.32', 'sk-xr6.32-hc-contract'),
            ('docket-xg4.29', 'docket-xg4.29-footer'),
            ('sk-dlo', 'sk-dlo-build-names'),
            ('sk-xr6.63', 'sk-xr6.63-abcdefghijklmnopqrstuv'),  # 32 characters
        ):
            with self.subTest(ticket=ticket):
                branch = f'feat/{name}'
                brief = Path(self.cli('prepare', ticket, '--name', name, '--branch', branch))
                tree = self.tree.parent / name
                self.assertEqual(self.git('rev-parse', '--show-toplevel', cwd=tree), str(tree))
                self.assertEqual(self.git('branch', '--show-current', cwd=tree), branch)
                self.assertIn(f'- Build name: {name}\n', brief.with_name('loop.md').read_text())

    def test_new_build_refuses_name_over_32_characters_before_preparing(self):
        self.env['SLOT'] = '1'
        source = self.brief_source()
        name = 'sk-xr6.32-abcdefghijklmnopqrstuvw'
        branch = 'feat/too-long'
        for command, options in (('prepare', ()), ('go', ('--from', source)),
                                 ('go', ('--self', '--design', 'none'))):
            with self.subTest(command=command, options=options):
                self.log.write_text('')
                error = self.cli(command, 'sk-xr6.32', '--name', name, '--branch', branch, *options, code=2)
                self.assertIn('32 characters', error)
                self.assertIn('got 33', error)
                self.assertFalse((self.root / name).exists())
                self.assertEqual(self.git('branch', '--list', branch), '')
                self.assertFalse((self.repo / 'builds' / 'sk-xr6.32' / 'loop.md').exists())
                self.assertFalse(any(c[:2] in (['docket', 'slot'], ['hc', 'run']) for c in self.calls))

    def test_prepare_refuses_non_herdr_characters_in_ticket_prefix(self):
        for ticket in ('Demo-1', 'démø-2'):
            with self.subTest(ticket=ticket):
                error = self.cli('prepare', ticket, '--name', f'{ticket}-build',
                                 '--branch', f'feat/{ticket}', code=2)
                self.assertIn('a-z, 0-9, -, _, and .', error)
                self.assertFalse((self.root / f'{ticket}-build').exists())

    def fill(self, design=NONE):
        text = self.brief.read_text().replace('<<FILL: Design>>', design)
        self.brief.write_text(re.sub('<<FILL: .*?>>', 'done', text))

    def sections(self):
        return {name: f'  {name} \\1  \n### Detail\n- test  '
                for name in re.findall(r'<<FILL: (.*?)>>', self.brief.read_text())}

    def fill_from(self, sections, code=0):
        source = self.root / 'input.md'
        source.write_text('\n'.join(f'## {key}\n{value}' for key, value in sections.items()))
        return self.cli('fill', 'demo-1', '--from', source, code=code)

    def park(self, *args, design=NONE):
        self.prepare(*args)
        self.fill(design)
        self.cli('start', 'demo-1')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'parked', '--allow-empty', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        self.env.update(ADDRESS='t10', HC_TERMINAL_ID='t76', READY=json.dumps([CLAIM]),
                        CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}')

    def live_build(self, status, *args, design=NONE):
        self.park(*args, design=design)
        row = dict(address='t9', name='demo-1-build', state='live', cwd=str(self.tree))
        self.env.update(ADDRESS='t9', LIVE=status, TERMINALS=json.dumps([row]),
                        READY='[{"id":"demo-1","pickup":"turn_ended"}]',
                        STALLED='{"tickets":[{"id":"demo-1","accounted":{"kind":"turn_ended","terminal":"t9"}}]}',
                        CAPACITY='{"running":1,"next":[],"remaining":0,"status":"limit reached"}')
        self.log.write_text('')

    def stop_and_resume(self):
        self.env['NOTES'] = '- 2026-01-01 user: [instruction abc stop round 1 terminal t9] stop\n'
        self.assertIn('stop abc', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))
        self.env['NOTES'] += ('- 2026-01-02 user: [instruction early] other work\n'
                              '- 2026-01-02 user: [instruction early done] verified\n'
                              '- 2026-01-02 user: [instruction abc done] idle\n'
                              '- 2026-01-02 user: [instruction def] resume\n')
        self.assertIn('stop abc', self.cli('start', 'demo-1', code=2))
        self.env['NOTES'] += '- 2026-01-02 user: [instruction def done] resumed\n'
        self.cli('start', 'demo-1')

    def test_stop_before_launch(self):
        self.prepare()
        self.fill()
        self.stop_and_resume()

    def test_stop_before_send(self):
        self.live_build('idle')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill_from(dict(self.sections(), Design=NONE))
        self.stop_and_resume()

    def test_round_from_findings(self):
        self.live_build('idle')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        before = self.brief.read_text()
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        brief = self.docs/'brief-r2.md'
        after = brief.read_text()
        self.assertIn('## This round\nFix the gate.', after)
        self.assertIn('- Report: ~/ticket repo/builds/demo-1/report-r2.md\n', after)
        self.assertNotIn(str(self.root), self.loop.read_text())
        self.assertEqual(after.split('## Read first')[1], before.split('## Read first')[1])
        self.assertEqual(after.split('## Goal')[1].split('## This round')[0],
                         before.split('## Goal')[1].split('## Read first')[0])
        self.assertIn(['hc', 'send', 't9', self.prompt(brief)], self.calls)

        (self.repo/'sent').unlink()  # The fake build is idle again.
        (self.docs/'report-r2.md').write_text('second report')
        self.env.update(BRIEF_SUFFIX='-r3', REPORT_SUFFIX='-r3')
        source.write_text('## This round\nRetest.\n## Goal\nNew goal\n## Done when\nGreen')
        self.cli('round', 'demo-1', '--from', source)
        third = (self.docs/'brief-r3.md').read_text()
        self.assertIn('## Goal\nNew goal', third)
        self.assertIn('## Done when\nGreen', third)
        self.assertEqual(third.count('closeout.py gate demo-1 --gate'), 1)
        self.assertNotIn('Fix the gate.', third)
        self.assertEqual(third.split('## Skills')[1].split('## Done when')[0],
                         before.split('## Skills')[1].split('## Done when')[0])

    def test_round_from_requires_findings_before_advancing(self):
        self.live_build('idle')
        before = self.loop.read_bytes()
        source = self.root/'findings.md'
        source.write_text('## Goal\nNot enough')
        self.assertIn('## This round', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def stalled(self, kind):
        return json.dumps({'tickets': [{'id': 'demo-1', 'accounted': {'kind': kind, 'terminal': 't9'}}]})

    def test_refused_round_leaves_loop_and_brief_untouched(self):
        self.live_build('idle')
        source = self.root / 'findings.md'
        source.write_text('## This round\nFix the gate.')
        before = self.loop.read_bytes()
        self.env['STALLED'] = self.stalled('in_review')
        self.assertIn('inspect docket stalled (in_review)', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse((self.docs / 'brief-r2.md').exists())
        self.assertFalse((self.docs / 'report-r2.md').exists())
        self.assertFalse(any(call[:2] == ['hc', 'send'] for call in self.calls))

        self.env['STALLED'] = self.stalled('turn_ended')
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertTrue((self.docs / 'brief-r2.md').exists())
        self.assertIn('- Fix rounds: 1\n', self.loop.read_text())
        self.assertNotIn('- Fix rounds: 2\n', self.loop.read_text())

    def previous_terminal_loop(self):
        self.park()  # Terminal t9, launched by an earlier start.
        self.loop.write_text(self.loop.read_text().replace('- Terminal: t9\n', '- Previous terminal: t8\n- Terminal: t9\n'))
        self.env.update(TERMINALS='[{"address":"t9","name":"demo-1-build","state":"finished"}]',
                        READY='[{"id":"demo-1","pickup":"unclaimed"}]')
        source = self.root / 'findings.md'
        source.write_text('## This round\nFix the gate.')
        return source

    def test_round_on_loop_with_previous_terminal_writes_one(self):
        source = self.previous_terminal_loop()
        self.env.update(CAPACITY='{"running":0,"next":["demo-1"]}')
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't10')
        loop = self.loop.read_text()
        self.assertEqual(re.findall('^- Previous terminal: (.*)$', loop, re.M), ['t9'])
        self.assertEqual(re.findall('^- Terminal: (.*)$', loop, re.M), ['t10'])
        self.assertIn(str(self.docs / 'brief-r2.md'), self.stdout.splitlines())

    def test_refused_round_at_start_rolls_back_with_rerun_hint(self):
        source = self.previous_terminal_loop()
        self.env['CAPACITY'] = '{"running":1,"next":[],"remaining":0,"status":"limit reached"}'
        before = self.loop.read_bytes()
        self.log.write_text('')
        stderr = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertIn('limit reached', stderr)
        self.assertIn('rolled back', stderr)
        self.assertIn(f'launch.py round demo-1 --from {source}', stderr)
        self.assertEqual(self.stdout, '')
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse((self.docs / 'brief-r2.md').exists())
        self.assertFalse((self.docs / 'report-r2.md').exists())
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['docket', 'stage']) for c in self.calls))

    def test_refused_round_on_other_pickup_leaves_documents_untouched(self):
        self.live_build('idle')
        source = self.root / 'findings.md'
        source.write_text('## This round\nFix the gate.')
        before = self.loop.read_bytes()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.assertIn('cannot resume pickup waiting_for_slot', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse((self.docs / 'brief-r2.md').exists())
        self.assertFalse((self.docs / 'report-r2.md').exists())

    def test_round_sends_brief_to_idle_build_once(self):
        self.live_build('idle')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.assertEqual(self.brief, self.docs/'brief-r2.md')
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.unchanged('start', 'already attempted')
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))
        self.assertEqual([c for c in self.calls if c[:2] in (['hc', 'send'], ['hc', 'run'])],
                         [['hc', 'send', 't9', self.prompt(self.brief)]])
        loop = self.loop.read_text()
        for line in ('Terminal: t9', 'Fix rounds: 1', 'Report: ~/ticket repo/builds/demo-1/report-r2.md',
                     'Startup: state=live status=working turn=4'):
            self.assertIn(f'- {line}\n', loop)

    def test_round_refuses_mid_turn_at_prepare_and_start(self):
        self.live_build('working')
        self.unchanged('round', 'mid-turn')
        self.env['LIVE'] = 'idle'
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['LIVE'] = 'working'
        self.unchanged('start', 'mid-turn')
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_failed_send_retries_same_round_and_confirms_only_new_turn(self):
        self.live_build('done')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['SEND_ERROR'] = '1'
        self.unchanged('start', 'send')
        del self.env['SEND_ERROR']
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertIn('Startup: state=live status=done turn=5', self.loop.read_text())
        self.assertEqual(self.loop.read_text().count('Fix rounds: 1'), 1)

    def test_resume_parked_build(self):
        self.park()
        self.env['TERMINALS'] = '[{"address":"t9","name":"demo-1-build","state":"finished"}]'
        # Every pi build leaves its harness log folder at the worktree root.
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/jev-lens.log').touch()
        log = self.tree/'skills/dispatch/.pi/jev-lens.log'
        log.parent.mkdir(parents=True)
        log.touch()
        (self.tree/'sub/.pi').mkdir(parents=True)
        (self.tree/'sub/.pi/x.log').touch()
        self.assertIn('already attempted', self.cli('start', 'demo-1', code=2))
        self.brief = self.docs/'brief-r2.md'
        self.assertEqual(self.cli('round', 'demo-1'), str(self.brief))
        text = self.brief.read_text()
        self.assertIn('- Coordinator: Herdr terminal t76\n', text)
        self.assertIn('## Read first\n- ~/ticket repo/builds/demo-1/report.md', text)
        self.assertIn('- Report: ~/ticket repo/builds/demo-1/report-r2.md\n', text)
        self.assertIn('## This round\n<<FILL: This round>>', text)
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't10')
        run = [c for c in self.calls if c[:2] == ['hc', 'run']][-1]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertIn(str(self.brief), [c for c in self.calls if c[:2] == ['hc', 'send']][-1][-1])
        loop = self.loop.read_text()
        for line in ('Previous terminal: t9', 'Terminal: t10', 'Coordinator: t76', 'Fix rounds: 1',
                     'Base SHA: ' + self.git('rev-parse', 'HEAD'),
                     'Round HEAD: ' + self.git('rev-parse', 'HEAD', cwd=self.tree)):
            self.assertIn('- ' + line + '\n', loop)
        self.assertEqual(loop.count('- Design: '), 1)
        self.assertEqual(loop.count('- Startup: '), 4)  # Each Pi start: pinned, then working.
        (self.docs/'report-r2.md').write_text('second report')
        self.env.update(BRIEF_SUFFIX='-r3', REPORT_SUFFIX='-r3', TERMINALS='[]')
        third = Path(self.cli('round', 'demo-1'))
        self.assertIn('- ~/ticket repo/builds/demo-1/report-r2.md\n', third.read_text())
        loop = self.loop.read_text()
        self.assertEqual(re.findall('^- Previous terminal: (.*)$', loop, re.M), ['t10'])
        self.assertIn('- Fix rounds: 2\n', loop)
        self.assertNotIn('- Terminal:', loop)

    def unchanged(self, event, reason):
        before = self.loop.read_bytes()
        self.assertIn(reason, self.cli(event, 'demo-1', code=2))
        self.assertEqual(self.loop.read_bytes(), before)

    def test_start_uses_docket_loop_state(self):
        self.prepare()
        self.env['LOOP'] = json.dumps(dict(ticket='demo-1', tickets=['demo-1'], state='launched', design=[]))
        self.unchanged('start', 'already attempted')
        self.env['LOOP'] = 'null'
        self.unchanged('start', 'invalid docket doc show')

    def test_sent_back_round_after_approval_logs_out_of_integrate_to_correct(self):
        self.live_build('idle')
        self.loop.write_text(self.loop.read_text() + ''.join(
            '- Stage log: ' + json.dumps(dict(at='2026-12-18T10:00:00Z', kind='stage', graph='allowed', reason='r',
                                              evidence='e', foreman='t9', **{'from': frm, 'to': to})) + '\n'
            for frm, to in [('build', 'review'), ('review', 'publish'), ('publish', 'merge-approval'),
                            ('merge-approval', 'integrate')]))
        (self.root/'stages.json').write_text(json.dumps({'demo-1': 'integrate'}))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the failed check.')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual([s[:2] for s in self.stages()[-2:]], [('integrate', 'review'), ('review', 'correct')])
        self.assertTrue(all(s[2] == 'allowed' for s in self.stages()))
        self.assertEqual(self.docket_stage(), 'correct')

    def test_round_requires_launched_build(self):
        self.prepare()
        self.unchanged('round', 'no launched terminal')

    def test_round_checks_ownership_twice(self):
        self.park('--also', 'demo-2')
        for ticket in ('demo-1', 'demo-2'):
            self.env['LABEL'] = 'ticket=' + ticket
            self.unchanged('round', ticket)
        del self.env['LABEL']
        for state in ('live', 'stopped'):
            self.env['TERMINALS'] = json.dumps([dict(address='t9', state=state, cwd='/other')])
            self.unchanged('round', 't9')
        self.env['TERMINALS'] = '[{"address":"t9","name":"demo-1-build","state":"finished"}]'
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['TERMINALS'] = '[{"address":"t9","state":"live","cwd":"/other"}]'
        self.unchanged('start', 't9')

    def test_round_flags_only_untracked_ticket_copies(self):
        self.park()
        ticket = self.tree/'tickets/demo-1.md'
        ticket.parent.mkdir(exist_ok=True)
        ticket.write_text('local work')
        self.unchanged('round', '?? tickets/demo-1.md. Possible stray copy: the ticket lives in '
                       'the main checkout; the coordinator may delete this copy only if the files match.')
        self.assertEqual(ticket.read_text(), 'local work')
        self.git('add', 'tickets/demo-1.md', cwd=self.tree)
        self.assertNotIn('stray copy', self.cli('round', 'demo-1', code=2))

    def test_round_requires_clean_recorded_tree(self):
        self.park()
        log = self.tree/'skills/dispatch/.pi/jev-lens.log'
        log.parent.mkdir(parents=True)
        log.touch()
        runtime = self.tree/'sub/.pi'
        runtime.parent.mkdir()
        runtime.symlink_to(log.parent)
        with self.subTest('symlink'):
            self.unchanged('round', '?? sub/.pi')
        runtime.unlink()
        other = self.tree/'sub/x.log'
        other.touch()
        with self.subTest('ordinary file'):
            self.unchanged('round', '?? sub/x.log')
        other.unlink()
        runtime.mkdir()
        (runtime/'config').touch()
        self.git('add', 'sub/.pi/config', cwd=self.tree)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'track config', cwd=self.tree)
        (runtime/'x.log').touch()
        self.unchanged('round', '?? sub/.pi/x.log')
        (runtime/'x.log').unlink()
        log.unlink()
        self.git('branch', '-m', 'wrong', cwd=self.tree)
        self.unchanged('round', 'expected branch')
        self.git('worktree', 'remove', self.tree)
        self.unchanged('round', 'worktree')
        self.assertFalse((self.docs/'brief-r2.md').exists())

    def test_round_document_collision(self):
        self.park()
        self.env['REPORT_SUFFIX'] = '-r3'
        self.unchanged('round', 'mismatch')
        del self.env['REPORT_SUFFIX']
        existing = self.docs/'brief-r2.md'
        existing.write_text('mine')
        self.unchanged('round', 'existing')
        self.assertEqual(existing.read_text(), 'mine')

    def test_round_rechecks_claim_and_capacity(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        for pickup in ('held', 'needs_design', 'turn_ended', 'build_error', 'build_blocked',
                       'building', 'waiting_on_you', 'waiting_for_slot', 'in_review'):
            self.env['READY'] = json.dumps([dict(id='demo-1', pickup=pickup)])
            self.unchanged('start', 'demo-1')
        self.env['READY'] = '[]'
        self.unchanged('start', 'in_progress')
        for stale in (False, 1, 'true'):
            self.env['READY'] = json.dumps([dict(CLAIM, stale_claim=stale)])
            self.unchanged('start', 'building')
        self.env.update(READY=json.dumps([CLAIM]), LABEL='ticket=demo-1')
        self.unchanged('start', 'demo-1')
        del self.env['LABEL']
        self.env['CAPACITY'] = '{"running":1,"remaining":0,"next":[]}'
        self.unchanged('start', 'capacity')
        self.log.write_text('')
        self.env.update(READY='[{"id":"demo-1","pickup":"unclaimed"}]', CAPACITY='{"running":0,"next":["demo-1"]}')
        self.assertEqual(self.cli('start', 'demo-1'), 't10')
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))

    def test_undo_window_prevents_resume_from_either_read(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        for pickup, kind in (('waiting_for_undo', 'stalled'), ('unclaimed', 'waiting_for_undo')):
            with self.subTest(pickup=pickup, kind=kind):
                self.env['READY'] = json.dumps([dict(id='demo-1', pickup=pickup)])
                row = dict(id='demo-1', accounted=dict(kind=kind))
                self.env['STALLED'] = json.dumps(dict(tickets=[row], skipped=[]))
                self.unchanged('start', 'wait for the undo window to end')

    def test_round_rejects_holds_and_accounted_work(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['READY'] = json.dumps([dict(CLAIM, hold=HOLD)])
        self.unchanged('start', 'docket release demo-1')
        self.env['READY'] = json.dumps([CLAIM])
        for kind in ('in_review', 'held', 'asked', 'turn_ended'):
            row = dict(id='demo-1', accounted=dict(kind=kind, reason=HOLD['reason']))
            self.env['STALLED'] = json.dumps(dict(tickets=[row], skipped=[]))
            self.unchanged('start', 'docket release demo-1' if kind == 'held' else kind)

    def test_round_checks_current_pick_and_cannot_drop_it(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.park(design=LINE)
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill(LINE)
        self.env['QUESTION'] = json.dumps(dict(QUESTION, design_approved=False))
        self.unchanged('start', 'current approval')
        self.env['MARKED'] = ''
        self.brief.write_text(self.brief.read_text().replace(LINE, NONE))
        self.unchanged('start', 'Design')

    def test_round_refreshes_specified_quote_without_changing_loop_design(self):
        self.env['SPECIFIED'] = 'demo-1'
        self.park(design=SPECIFIED)
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill(SPECIFIED + '\n> Outdated quote.')
        self.cli('start', 'demo-1')
        text = self.brief.read_text()
        self.assertNotIn('Outdated quote.', text)
        self.assertEqual(text.count(SPECIFIED + '\n> Align left.\n> Keep it blue.'), 1)
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [SPECIFIED])

    def test_round_can_gain_an_approved_pick(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.fill(LINE)
        self.cli('start', 'demo-1')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [LINE])
        self.assertIn('- Design replaced: ' + NONE, self.loop.read_text())

    def park_without_design_line(self):
        # Builds launched before 2026-12-14 have no Design line in loop.md.
        self.park()
        self.loop.write_text(re.sub('^- Design: .*\n', '', self.loop.read_text(), flags=re.M))
        self.assertNotIn('- Design', self.loop.read_text())
        self.brief = Path(self.cli('round', 'demo-1'))

    def test_round_for_record_without_design_line(self):
        self.park_without_design_line()
        self.fill()
        self.assertEqual(self.cli('start', 'demo-1'), 't10')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [NONE])
        self.assertNotIn('- Design replaced', self.loop.read_text())

    def test_round_for_record_without_design_line_checks_pick(self):
        self.park_without_design_line()
        self.env['MARKED'] = 'demo-1'
        self.env['QUESTION'] = json.dumps(dict(QUESTION, design_approved=False))
        self.fill(LINE)
        self.unchanged('start', 'Design')
        self.env['QUESTION'] = json.dumps(QUESTION)
        self.cli('start', 'demo-1')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [LINE])
        self.assertIn('- Design replaced: no line recorded', self.loop.read_text())

    def test_round_renders_the_recorded_pick(self):
        """round writes brief-rN.md's Design from the loop's pick, not from the previous brief."""
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.live_build('idle', design=LINE)
        other = 'Other colour'
        newer = f'demo-1 demo-q-1 {"c" * 64} {other}'
        question = dict(QUESTION, proposal='c' * 64, approved_option=other, answer={'pick': [other]},
                        options=[other], design_options={other: {'badge': [IMAGE]}})
        self.env['QUESTION'] = json.dumps(question)
        self.cli('design', 'demo-1', '--design', newer)
        source = self.root / 'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        after = (self.docs / 'brief-r2.md').read_text()
        self.assertIn('## Design\n' + newer + '\n', after)
        self.assertNotIn(LINE, after)
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [newer])

    def test_round_refuses_fills_that_disagree_with_the_recorded_pick(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.live_build('idle', design=LINE)
        source = self.root / 'findings.md'
        source.write_text(f'## This round\nFix the gate.\n## Design\n{NONE}')
        before = self.loop.read_bytes()
        self.assertIn('fills disagree with loop.md', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse((self.docs / 'brief-r2.md').exists())

    def test_real_build_refuses_a_round_brief_with_mockups_only(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.park(design=LINE)
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill('Design round: mockups only')
        self.log.write_text('')

        self.unchanged('start', 'Design: expected')
        self.assertIn('- Design: ' + LINE + '\n', self.loop.read_text())
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))

    def test_round_rechecks_head(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'changed', '--allow-empty', cwd=self.tree)
        self.unchanged('start', 'HEAD changed')

    def go(self, *args, code=0):
        return self.cli('go', 'demo-1', '--name', 'demo-1-build', '--branch', 'feat/demo-1-launch',
                        *args, code=code)

    def limited_build(self):
        self.prepare('--model', 'launch/only')
        self.fill()
        self.cli('start', 'demo-1')
        self.log.write_text('')
        self.env.update(GET=json.dumps(dict(state='live', status=dict(app='pi', state='error'), turn=4,
                                            labels=dict(ticket='demo-1'), cwd=str(self.tree), name='demo-1-build')),
                        MODELS='provider model context\nopenai-codex gpt-6.3-astra 128K\nanthropic claude-opus-5-5 128K',
                        SCREEN='Error: 429 Too Many Requests\n───── /tmp ─\n─────\n49K (18.0%) • 55 tok/s    gpt-6.3-astra • medium\nBifrost · on',
                        AFTER_MODEL='───── /tmp ─\n─────\nCurrent model: anthropic/claude-opus-5-5\nBifrost · on',
                        AFTER_PIN='Current model: anthropic/claude-opus-5-5\njev: ok  Bifrost · pinned')
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))

    def typed_commands(self):
        commands = []
        for call in self.calls:
            if call[:2] == ['hc', 'keys']:
                keys = call[3:]
                if keys and keys[0] == '--':
                    keys = keys[1:]
                commands.append((call[2], keys))
        return commands

    def typed_texts(self):
        texts = []
        for _, keys in self.typed_commands():
            chars = []
            for key in keys:
                if key == 'space':
                    chars.append(' ')
                elif key in ('esc', 'enter'):
                    continue
                elif len(key) == 7 and key.startswith('shift+'):
                    chars.append(key[6].upper())
                else:
                    chars.append(key)
            texts.append(''.join(chars))
        return texts

    def test_fallback_switches_current_not_launch_model_and_pins_before_continuing(self):
        self.limited_build()
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_commands(), [
            ('t9', ['/', 'm', 'o', 'd', 'e', 'l', 'space',
                    'a', 'n', 't', 'h', 'r', 'o', 'p', 'i', 'c', '/',
                    'c', 'l', 'a', 'u', 'd', 'e', '-', 'o', 'p', 'u', 's', '-', '5', '-', '5',
                    'esc', 'enter']),
            ('t9', ['/', 'b', 'i', 'f', 'r', 'o', 's', 't', 'space', 'p', 'i', 'n',
                    'esc', 'enter']),
        ])
        sends = [call[2:] for call in self.calls if call[:2] == ['hc', 'send']]
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0][0], 't9')
        self.assertIn('Continue', sends[0][1])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertIn('demo-1 t9 openai-codex/gpt-6.3-astra -> anthropic/claude-opus-5-5: Error: 429 Too Many Requests', self.loop.read_text())
        self.assertIn('- Fallback model: anthropic/claude-opus-5-5', self.loop.read_text())

    def test_fallback_limit_cleared_continues_live_pi_on_current_model(self):
        self.limited_build()
        self.env['MODELS'] = 'openai-codex gpt-6.3-astra 128K'
        self.env['GET'] = json.dumps(dict(json.loads(self.env['GET']), status_ms=946684800000))
        self.env['SCREEN'] = ('Error: 429 Too Many Requests\n───── /tmp ─\n─────\n'
                              'Current model: openai-codex/gpt-6.3-astra')
        self.cli('fallback', 'demo-1', code=2)  # It already tried once; no alternate model was listed.
        self.cli('reset-limit', 'openai-codex/gpt-6.3-astra')
        self.log.write_text('')
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_commands(), [])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        send, = [c for c in self.calls if c[:2] == ['hc', 'send']]
        redeem, = [c for c in self.calls if c[:3] == ['docket', 'slot', 'redeem']]
        self.assertLess(self.calls.index(redeem), self.calls.index(send))
        self.assertEqual(send[2:], ['t9', 'Continue the interrupted build from where you stopped. Follow the same brief.'])
        self.assertEqual(self.events(), [('recovery', 'build')])
        self.assertIn('usage limit cleared for openai-codex/gpt-6.3-astra', self.loop.read_text())
        self.set_builder('pi', 'openai-codex/gpt-6.3-astra')
        self.env.update(READY='[{"id":"demo-2","pickup":"unclaimed"}]', CAPACITY='{"running":0,"next":["demo-2"]}')
        self.cli('prepare', 'demo-2', '--name', 'demo-2-next', '--branch', 'feat/next')
        self.assertIn('- Model: openai-codex/gpt-6.3-astra\n', (self.repo/'builds/demo-2/loop.md').read_text())
        self.assertIn('already attempted', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(sum(c[:2] == ['hc', 'send'] for c in self.calls), 1)

    def test_fallback_limit_cleared_can_mark_a_fresh_native_error(self):
        self.limited_build()
        self.cli('reset-limit', 'openai-codex/gpt-6.3-astra')
        self.native('error', '429 Too Many Requests')
        self.env['GET'] = json.dumps(dict(json.loads(self.env['GET']), status_ms=4070908800000))
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_texts(), ['/model anthropic/claude-opus-5-5', '/bifrost pin'])
        self.assertEqual(self.events(), [('fallback', 'build')])

    def test_fallback_limit_cleared_refuses_undated_error(self):
        self.limited_build()
        self.cli('reset-limit', 'openai-codex/gpt-6.3-astra')
        marks = self.root/'state/dispatch/limited.json'
        before = marks.read_text()
        self.assertIn('cannot date the limit error on openai-codex/gpt-6.3-astra relative to its reset',
                      self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(marks.read_text(), before)
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))

    def finished_pi_build_with_saved_error(self, error, *, startup=False):
        self.env['MODELS'] = GPT_LISTING
        self.prepare('--model', 'anthropic/claude-opus-5-5')
        self.fill()
        if startup:
            self.env['GET'] = json.dumps(dict(state='live', turn=1, status=dict(app='pi', state='error', msg=error)))
        self.cli('start', 'demo-1', code=1 if startup else 0)
        old = dict(address='t9', name='demo-1-build', state='finished', cwd=str(self.tree),
                   argv=['env', 'DEVSERVE_OWNER=demo-1-build', 'pi', '--model', 'anthropic/claude-opus-5-5'],
                   labels={'ticket': 'demo-1'}, turn=4, status=None)
        self.env.update(ADDRESS='t10', TERMINALS=json.dumps([old]), SLOT='1',
                        DETAILS=json.dumps({'t9': old, 't10': dict(state='live', turn=1,
                                                                  status=dict(app='pi', state='working'))}),
                        READ_SCREEN='To resume this session: pi --session saved-pi-session')
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        encoded = '--' + str(self.tree).lstrip('/').replace('/', '-') + '--'
        sdir = self.root/'.pi'/'agent'/'sessions'/encoded
        sdir.mkdir(parents=True)
        self.pi_session = sdir/'2026-12-19T00-00-00-000Z_saved-pi-session.jsonl'
        entries = [dict(type='session', version=3, id='saved-pi-session', cwd=str(self.tree)),
                   dict(type='message', id='error-msg', parentId=None, timestamp='2000-01-01T00:00:00.000Z',
                        message=dict(role='assistant', stopReason='error', errorMessage=error,
                                     provider='anthropic', model='claude-opus-5-5'))]
        self.pi_session.write_text(''.join(json.dumps(entry) + '\n' for entry in entries))
        self.log.write_text('')

    def test_fallback_resumes_finished_pi_build_on_credit_error(self):
        self.finished_pi_build_with_saved_error(CREDIT_ERROR)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'already worked', '--allow-empty', cwd=self.tree)
        work = self.tree/'in-progress.txt'
        work.write_text('keep this work')
        head = self.git('rev-parse', 'HEAD', cwd=self.tree)
        branch = self.git('branch', '--show-current', cwd=self.tree)
        self.env['GRANT_AFTER_ASK'] = self.env['CAPACITY']
        self.grants()
        self.cli('fallback', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertEqual(run[run.index('pi'):],
                         ['pi', '--model', 'openai-codex/gpt-6.2-sol', '--session', 'saved-pi-session',
                          'Continue the interrupted build from where you stopped. Follow the same brief.'])
        self.assertIn('docket.launch=42', run)
        self.assert_no_github_credentials(run, 'pi')
        self.assertEqual(self.typed_commands(), [])
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertLess(self.calls.index(['docket', 'slot', 'ask', 'demo-1', 'resume', '--json']), self.calls.index(run))
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), head)
        self.assertEqual(self.git('branch', '--show-current', cwd=self.tree), branch)
        self.assertEqual(work.read_text(), 'keep this work')
        self.assertIn('- Previous terminal: t9\n- Terminal: t10\n', self.loop.read_text())
        self.assertIn('- Fallback model: openai-codex/gpt-6.2-sol\n', self.loop.read_text())
        self.assertEqual(self.events(), [('fallback', 'build')])
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        self.assertEqual(set(marks), {'anthropic/claude-haiku-5-5', 'anthropic/claude-sonnet-5-5',
                                      'anthropic/claude-opus-5-5'})
        self.assertTrue(all(mark['until'] is None for mark in marks.values()))

    def test_fallback_limit_cleared_reopens_saved_pi_session_on_current_model(self):
        model = 'anthropic/claude-opus-5-5'
        self.finished_pi_build_with_saved_error(CREDIT_ERROR, startup=True)
        self.cli('reset-limit', model)
        marks = self.root/'state/dispatch/limited.json'
        before = marks.read_text()
        self.cli('fallback', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('docket.launch=42', run)
        self.assertEqual(run[run.index('pi'):], ['pi', '--model', model, '--session', 'saved-pi-session',
                                                'Continue the interrupted build from where you stopped. Follow the same brief.'])
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'keys']) for c in self.calls))
        self.assertEqual(marks.read_text(), before)
        self.assertIn('- Previous terminal: t9\n- Terminal: t10\n', self.loop.read_text())
        self.assertIn(f'usage limit cleared for {model}', self.loop.read_text())
        self.assertEqual(self.events(), [('recovery', 'prepare')])
        self.assertEqual(self.docket_stage(), 'build')

    def test_fallback_limit_cleared_does_not_renew_old_error_on_reopen(self):
        model = 'anthropic/claude-opus-5-5'
        self.finished_pi_build_with_saved_error(CREDIT_ERROR, startup=True)
        self.cli('reset-limit', model)
        marks = self.root/'state/dispatch/limited.json'
        before = marks.read_text()
        details = json.loads(self.env['DETAILS'])
        details['t10'].update(status_ms=946684800000, status=dict(app='pi', state='error', msg=CREDIT_ERROR))
        self.env['DETAILS'] = json.dumps(details)
        self.assertIn('fallback restart unconfirmed', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(marks.read_text(), before)
        self.assertIn('- Previous terminal: t9\n- Terminal: t10\n', self.loop.read_text())

    def test_fallback_after_exited_startup_logs_build_once(self):
        self.finished_pi_build_with_saved_error(CREDIT_ERROR, startup=True)
        self.assertEqual(self.docket_stage(), 'prepare')
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.events(), [('fallback', 'prepare')])
        self.assertEqual(self.stages().count(('prepare', 'build', 'allowed')), 1)
        self.assertEqual(self.docket_stage(), 'build')

    def test_fallback_keeps_reopened_terminal_even_if_first_turn_errors(self):
        self.finished_pi_build_with_saved_error(CREDIT_ERROR)
        details = json.loads(self.env['DETAILS'])
        details['t10']['status']['state'] = 'error'
        self.env['DETAILS'] = json.dumps(details)
        self.assertIn('fallback restart unconfirmed', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(self.events(), [('fallback', 'build')])
        self.assertIn('- Previous terminal: t9\n- Terminal: t10\n', self.loop.read_text())
        self.assertNotIn(['launch-failed', 'demo-1', '42', '--json'], self.slot_calls())

    def test_fallback_refuses_finished_pi_build_with_unrelated_error(self):
        self.finished_pi_build_with_saved_error('401 authentication failure')
        before = self.loop.read_text()
        self.assertIn('inspect stopped build: hc get t9', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))
        self.assertEqual(self.loop.read_text(), before)
        self.assertFalse((self.root/'state/dispatch/limited.json').exists())

    def test_fallback_refuses_finished_pi_after_a_later_successful_response(self):
        self.finished_pi_build_with_saved_error(CREDIT_ERROR)
        later = dict(type='message', id='success-msg', parentId='error-msg',
                     message=dict(role='assistant', stopReason='stop', content=[]))
        self.pi_session.write_text(self.pi_session.read_text() + json.dumps(later) + '\n')
        self.assertIn('inspect stopped build: hc get t9', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))
        self.assertFalse((self.root/'state/dispatch/limited.json').exists())

    def test_fallback_waits_for_resume_slot_before_relaunching_stopped_pi(self):
        self.finished_pi_build_with_saved_error(CREDIT_ERROR)
        self.slots(reply='{"state":"waiting"}')
        self.grants()
        before = self.loop.read_text()
        self.assertIn('waiting for a slot', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'resume', '--json']])
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))
        self.assertEqual(self.loop.read_text(), before)

    def test_fallback_refuses_a_live_pi_build_with_a_current_report(self):
        self.limited_build()
        (self.docs/'report.md').write_text('Current report awaiting review')
        self.assertIn('inspect stopped build: hc get t9', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))

    def test_fallback_waits_for_resume_slot_before_switching_live_pi(self):
        self.limited_build()
        self.slots(reply='{"state":"waiting"}')
        self.grants()
        before = self.loop.read_text()
        self.assertIn('waiting for a slot', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'resume', '--json']])
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))
        self.assertEqual(self.loop.read_text(), before)

    def test_fallback_refuses_to_switch_live_pi_without_a_matching_live_resume_grant(self):
        self.limited_build()
        self.slots()
        before = self.loop.read_text()
        for grant, message in (
                (('demo-1', 'resume', '2000-01-01T00:00:00Z'), 'grant for resume lapsed'),
                (('demo-1', 'fix_round', '2099-01-01T00:00:00Z'), 'granted to fix_round, not resume'),
                (('demo-2', 'resume', '2099-01-01T00:00:00Z'), 'no slot granted for resume')):
            with self.subTest(grant=grant):
                self.grants(grant)
                self.log.write_text('')
                self.assertIn(message, self.cli('fallback', 'demo-1', code=2))
                self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))
                self.assertEqual(self.loop.read_text(), before)

    def test_fallback_new_build_uses_first_listed_unlimited_then_reset_restores_default(self):
        self.limited_build()
        directory = self.root/'state'/'dispatch'
        directory.mkdir(parents=True)
        self.env['MODELS'] = f'{self.env["MODELS"]}\nhost default 128K\nother custom 128K'
        self.set_builder('pi', 'host/default')
        self.set_fallback('host/default', 'other/custom', 'anthropic/claude-opus-5-5')
        self.log.write_text('')
        self.env.update(SCREEN="Error: OpenAI API returned 429: You've hit your usage limit. Try again in 20 minutes.\n───── /tmp ─\n─────\nCurrent model: host/default",
                        AFTER_MODEL='Current model: other/custom')
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_texts(), ['/model other/custom'])
        self.assertEqual([c[3] for c in self.calls if c[:2] == ['hc', 'send']],
                         ['Continue the interrupted build from where you stopped. Follow the same brief.'])
        self.assertIsNotNone(json.loads((directory/'limited.json').read_text())['host/default']['until'])
        self.env.update(ADDRESS='t10', GET='{"state":"live","status":{"state":"working"},"turn":1}',
                        READY='[{"id":"demo-2","pickup":"unclaimed"}]', CAPACITY='{"running":0,"next":["demo-2"]}')
        self.cli('prepare', 'demo-2', '--name', 'demo-2-next', '--branch', 'feat/next')
        self.brief = self.repo/'builds/demo-2/brief.md'
        self.fill()
        self.cli('start', 'demo-2')
        self.assertEqual([c for c in self.calls if c[:2] == ['hc', 'run']][-1][-1], 'other/custom')
        self.cli('reset-limit', 'host/default')
        self.cli('prepare', 'demo-3', '--name', 'demo-3-reset', '--branch', 'feat/reset')
        self.assertIn('- Model: host/default', (self.repo/'builds/demo-3/loop.md').read_text())

    def test_fallback_expiry_and_explicit_pin(self):
        default = self.cli('model', 'show').splitlines()[0].split(': ', 1)[1]
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({default: {'until': '2000-01-01T00:00:00.905031462Z'},
                                                      'other/custom': {'until': None}}))
        self.prepare()
        self.assertIn(f'- Model: {default}', self.loop.read_text())
        self.cli('prepare', 'demo-2', '--name', 'demo-2-next', '--branch', 'feat/next', '--model', 'other/custom')
        self.assertIn('- Model: other/custom', (self.repo/'builds/demo-2/loop.md').read_text())

    def test_fallback_no_remaining_model_proposes_one_question_without_sending(self):
        self.limited_build()
        self.env['MODELS'] = 'openai-codex gpt-6.3-astra 128K'
        error = self.cli('fallback', 'demo-1', code=2)
        self.assertIn('skipping unlisted fallback anthropic/', error)
        self.assertEqual(error.count('docket question new --ticket demo-1'), 1)
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'run'], ['docket', 'question']) for c in self.calls))
        self.assertIn('429 Too Many Requests', self.loop.read_text())

    def test_fallback_refuses_quotes_stale_evidence_holds_and_missing_current_model(self):
        self.limited_build()
        for screen in ('Example: Error: 429 Too Many Requests\nCurrent model: a/b',
                       'Error: 429 Too Many Requests\nLaunch model: a/b',
                       'For example:\nError: 429 Too Many Requests\nCurrent model: a/b',
                       'Error: 429 Too Many Requests\nCurrent model: a/b\nNew successful turn',
                       'Error: 429 Too Many Requests\nCurrent model: a/b\nBifrost · pinned (example)',
                       'Error: 429 Too Many Requests\nError: connection lost\nCurrent model: a/b',
                       'Error: 429 Too Many Requests\nI fixed it.\nCurrent model: a/b',
                       '> Error: rate limit exceeded\nCurrent model: a/b',
                       'Error: 401 authentication failure\nCurrent model: a/b'):
            self.env.update(SCREEN=screen)
            self.cli('fallback', 'demo-1', code=2)
        self.env.update(SCREEN='Error: rate limit exceeded\nCurrent model: a/b', HOLDS='{"demo-1":{"waits_on":"owner"}}')
        self.assertIn('held', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertFalse((self.root/'state/dispatch/limited.json').exists())

    def native(self, state, msg):
        row = json.loads(self.env['GET'])
        row['status'].update(state=state, msg=msg)
        self.env['GET'] = json.dumps(row)

    def test_fallback_reads_wrapped_limit_from_native_error_and_skips_pi_bug_hint(self):
        # sk-h4j: Pi wrapped the 429 and printed its /bug hint last; hc's native status kept the full text.
        self.limited_build()
        allowance = ("429 You've reached your monthly Google AI Ultra allowance in third-party apps. "
                     "Switch to a Gemini API key or wait for it to reset. Learn more: https://ai.dev/conne")
        self.native('error', allowance)
        self.env['SCREEN'] = ("Error: 429 You've reached your monthly Google AI Ultra allowance in third-party apps. Learn more:\n"
                              "https://ai.dev/connect\n"
                              "If this looks like a pi bug, use /bug to send a report to the developers.\n"
                              "───── /tmp ─\n─────\n19K (1.8%)    gpt-6.3-astra • medium")
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_texts(), ['/model anthropic/claude-opus-5-5', '/bifrost pin'])
        self.assertFalse(any(c[3].startswith('/') for c in self.calls if c[:2] == ['hc', 'send']))
        self.assertIn(f'openai-codex/gpt-6.3-astra -> anthropic/claude-opus-5-5: Error: {allowance}', self.loop.read_text())

    def test_fallback_skips_pi_bug_hint_after_single_line_error(self):
        self.limited_build()
        self.env['SCREEN'] = ('Error: Codex error: The usage limit has been reached\n'
                              'If this looks like a pi bug, use /bug to send a report to the developers.\n'
                              '───── /tmp ─\n─────\n'
                              'Current model: openai-codex/gpt-6.3-astra')
        self.cli('fallback', 'demo-1')
        self.assertIn('Error: Codex error: The usage limit has been reached', self.loop.read_text())

    def test_fallback_ignores_native_message_unless_error_state_names_a_limit(self):
        self.limited_build()
        self.env['SCREEN'] = 'If this looks like a pi bug, use /bug to send a report.\nCurrent model: a/b'
        for state, msg in (('idle', '429 Too Many Requests'), ('error', '401 authentication failure'),
                           ('error', None)):
            self.native(state, msg)
            self.cli('fallback', 'demo-1', code=2)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertFalse((self.root/'state/dispatch/limited.json').exists())

    def test_fallback_requires_exact_model_after_pin_and_never_replays_attempt(self):
        self.limited_build()
        self.env['AFTER_PIN'] = 'Current model: anthropic/claude-opus-5-5-other\nBifrost · pinned'
        self.assertIn('unconfirmed', self.cli('fallback', 'demo-1', code=2))
        self.assertIn('already attempted', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(self.typed_texts(), ['/model anthropic/claude-opus-5-5', '/bifrost pin'])
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertEqual(self.events(), [('fallback', 'build')])

    def test_fallback_second_limit_stops_and_stays_stopped_on_repeat_wake(self):
        self.limited_build()
        self.cli('fallback', 'demo-1')
        self.env['GET'] = json.dumps(dict(json.loads(self.env['GET']), turn=5))
        (self.repo/'screen').write_text('Error: Extra usage is disabled\nCurrent model: anthropic/claude-opus-5-5')
        self.log.write_text('')
        self.assertEqual(self.cli('fallback', 'demo-1', code=2).count('docket question new'), 1)
        self.assertNotIn('docket question new', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertEqual(self.loop.read_text().count('Extra usage is disabled'), 1)

    def test_fallback_unconfirmed_target_never_gets_pin_or_continuation(self):
        self.limited_build()
        self.env['AFTER_MODEL'] = '/model anthropic/claude-opus-5-5\nCurrent model: wrong/claude-opus-5-5'
        self.assertIn('unconfirmed', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(self.typed_texts(), ['/model anthropic/claude-opus-5-5'])
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_fallback_refuses_screen_without_editor_rules_and_types_nothing(self):
        self.limited_build()
        self.env['SCREEN'] = 'Error: 429 Too Many Requests\nCurrent model: openai-codex/gpt-6.3-astra'
        self.assertIn('empty Pi editor', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'keys'], ['hc', 'send']) for c in self.calls))

    def test_fallback_refuses_non_empty_editor_and_types_nothing(self):
        self.limited_build()
        self.env['SCREEN'] = (
            'Error: 429 Too Many Requests\n'
            '───── /tmp ─\n'
            'unfinished user draft\n'
            '─────\n'
            '49K (18.0%) • 55 tok/s    gpt-6.3-astra • medium\n'
            'Bifrost · on'
        )
        self.assertIn('empty Pi editor', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'keys'], ['hc', 'send']) for c in self.calls))

    def test_fallback_refuses_non_empty_editor_before_typing_second_command(self):
        self.limited_build()
        self.env['AFTER_MODEL'] = (
            '───── /tmp ─\n'
            'draft typed during switch\n'
            '─────\n'
            '49K (18.0%) • 55 tok/s    anthropic/claude-opus-5-5 • medium\n'
            'Bifrost · on'
        )
        self.assertIn('unconfirmed model switch', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(self.typed_texts(), ['/model anthropic/claude-opus-5-5'])
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_fallback_refuses_draft_appearing_right_before_typing(self):
        self.limited_build()
        draft = (
            'Error: 429 Too Many Requests\n'
            '───── /tmp ─\n'
            'draft typed just before keys\n'
            '─────\n'
            '49K (18.0%) • 55 tok/s    gpt-6.3-astra • medium\n'
            'Bifrost · on'
        )
        self.env['SCREEN_SEQ'] = json.dumps([self.env['SCREEN'], draft])
        self.assertIn('empty Pi editor', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'keys'], ['hc', 'send']) for c in self.calls))

    def test_fallback_refuses_unsupported_key_char_without_typing(self):
        self.limited_build()
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        self.env['MODELS'] = f'{self.env["MODELS"]}\nvendor model:v1 128K'
        self.set_fallback('vendor/model:v1')
        self.assertIn('unsupported key', self.cli('fallback', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'keys'], ['hc', 'send']) for c in self.calls))

    def test_fallback_encodes_uppercase_letters_with_shift(self):
        self.limited_build()
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        self.env['MODELS'] = f'{self.env["MODELS"]}\nVendor Model-A 128K'
        self.set_fallback('Vendor/Model-A')
        self.env.update(
            SCREEN='Error: 429 Too Many Requests\n───── /tmp ─\n─────\n49K (18.0%) • 55 tok/s    gpt-6.3-astra • medium',
            AFTER_MODEL='Current model: Vendor/Model-A',
        )
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_commands(), [
            ('t9', ['/', 'm', 'o', 'd', 'e', 'l', 'space',
                    'shift+v', 'e', 'n', 'd', 'o', 'r', '/',
                    'shift+m', 'o', 'd', 'e', 'l', '-', 'shift+a',
                    'esc', 'enter']),
        ])

    def test_go_with_issue_chat(self):
        self.env['ISSUE_CHAT'] = '1'
        self.assertIn('provider/model', self.prepare('--model', 'test-model', code=2))

    def test_go(self):
        self.assert_go_launches('anthropic/claude-haiku-5-5')

    def test_go_launches_with_full_build_name(self):
        name = 'docket-xg4.29-footer'
        self.env.update(READY='[{"id":"docket-xg4.29","pickup":"unclaimed"}]',
                        CAPACITY='{"running":0,"next":["docket-xg4.29"]}')
        self.assertEqual(self.cli('go', 'docket-xg4.29', '--name', name, '--branch', 'feat/footer',
                                  '--from', self.brief_source()).splitlines()[-1], 't9')
        tree = self.tree.parent / name
        self.assertEqual(self.git('rev-parse', '--show-toplevel', cwd=tree), str(tree))
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(tree))
        self.assertEqual(run[run.index('--name') + 1], name)
        self.assertIn('herdr.space=docket-xg4.29-footer', self.run_labels(run))

    def test_go_reuses_explicit_worktree_without_changing_build_name(self):
        tree = self.root / 'another folder'
        branch = 'feat/contract'
        self.git('worktree', 'add', '-q', '-b', branch, str(tree))
        self.assertEqual(self.cli('go', 'demo-1', '--name', 'demo-1-hc-contract', '--branch', branch,
                                  '--worktree', tree, '--from', self.brief_source()).splitlines()[-1], 't9')
        self.assertFalse((self.tree.parent / 'demo-1-hc-contract').exists())
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(tree))
        self.assertEqual(run[run.index('--name') + 1], 'demo-1-hc-contract')
        self.assertIn('herdr.space=demo-1-hc-contract', self.run_labels(run))

    def test_new_build_refuses_invalid_names_before_preparing_or_taking_slots(self):
        self.env['SLOT'] = '1'
        source = self.brief_source()
        for command, options in (('prepare', ()), ('go', ('--from', source)),
                                 ('go', ('--self', '--design', 'none'))):
            for name in ('xr6-32-hc-contract', 'sk-xr6-32-hc-contract', 'sk-xr6.33-hc-contract', 'counted',
                         'sk-xr6.32', 'sk-xr6.32-hc.contract', 'sk-xr6.32-hc--contract',
                         'sk-xr6.32-HC-contract'):
                with self.subTest(command=command, options=options, name=name):
                    self.log.write_text('')
                    error = self.cli(command, 'sk-xr6.32', '--name', name, '--branch', 'feat/contract',
                                     *options, code=2)
                    self.assertIn('<ticket id>-<slug>', error)
                    self.assertIn('sk-xr6.32-build', error)
                    self.assertFalse((self.tree.parent / name).exists())
                    self.assertFalse((self.repo / 'builds').exists())
                    self.assertFalse(any(c[:2] in (['docket', 'slot'], ['hc', 'run']) for c in self.calls))

    def test_builder_model_comes_from_worker_file_on_next_launch(self):
        self.prepare()
        self.assertIn('- Model: anthropic/claude-haiku-5-5\n', self.loop.read_text())
        self.fill()
        self.set_builder('pi', 'openai-codex/gpt-6.1-sol')
        self.log.write_text('')
        self.cli('start', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.1-sol')
        self.assertIn('- Model: openai-codex/gpt-6.1-sol\n', self.loop.read_text())

    def test_model_flag_overrides_one_launch(self):
        self.prepare('--model', 'provider/one-off')
        self.fill()
        self.cli('start', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'provider/one-off')
        self.cli('prepare', 'demo-2', '--name', 'demo-2-next', '--branch', 'feat/next')
        self.assertIn('- Model: anthropic/claude-haiku-5-5\n', (self.repo/'builds/demo-2/loop.md').read_text())

    def test_model_set_is_gone_and_points_at_worker_file(self):
        error = self.cli('model', 'set', 'first/example', code=2)
        self.assertIn('factory/workers/builder/worker.md', error)
        self.assertFalse((self.root/'state/dispatch/model').exists())

    def test_old_host_default_and_fallback_files_are_ignored(self):
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'model').write_text('other/custom\n')
        (state/'fallback').write_text('other/custom\n')
        shown = self.cli('model', 'show')
        self.assertIn('Default: anthropic/claude-haiku-5-5', shown)
        self.assertIn(f'Ignored: {state/"model"}', shown)
        self.assertIn(f'Ignored: {state/"fallback"}', shown)
        self.prepare()
        self.assertIn('- Model: anthropic/claude-haiku-5-5\n', self.loop.read_text())

    def test_limited_builder_falls_back_through_factory_list_skipping_limited(self):
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({
            'anthropic/claude-haiku-5-5': {'reason': 'Error: 429', 'until': None},
            'anthropic/claude-sonnet-5-5': {'reason': 'Error: 429', 'until': None},
            'openai-codex/gpt-6.3-astra': {'reason': 'Error: 429', 'until': None}}))
        self.env['MODELS'] = ('provider model context\nanthropic claude-haiku-5-5 1M\nanthropic claude-sonnet-5-5 1M\n'
                              'openai-codex gpt-6.3-astra 128K\nanthropic claude-opus-5-5 1M')
        self.prepare()
        self.assertIn('- Model: anthropic/claude-opus-5-5\n', self.loop.read_text())

    def test_limited_builder_without_listed_fallback_proposes_one_question(self):
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({
            'anthropic/claude-haiku-5-5': {'reason': 'Error: 429', 'until': None},
            'anthropic/claude-sonnet-5-5': {'reason': 'Error: 429', 'until': None},
            'openai-codex/gpt-6.3-astra': {'reason': 'Error: 429', 'until': None},
            'claude:claude-haiku-5-5': {'reason': 'Error: 429', 'until': None},
            'claude:claude-sonnet-5-5': {'reason': 'Error: 429', 'until': None}}))
        self.env['MODELS'] = ('provider model context\nanthropic claude-haiku-5-5 1M\nanthropic claude-sonnet-5-5 1M\n'
                              'openai-codex gpt-6.3-astra 128K')
        error = self.prepare(code=2)
        self.assertIn('no unlimited fallback', error)
        self.assertEqual(error.count('docket question new --ticket demo-1'), 1)
        self.assertFalse(self.loop.exists())

    def test_complex_slice_flag_starts_on_factory_opus(self):
        self.prepare('--complex')
        self.assertIn('- Model: anthropic/claude-opus-5-5\n', self.loop.read_text())
        self.assertIn('- Model policy: complex\n', self.loop.read_text())
        self.fill()
        self.log.write_text('')
        self.cli('start', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'anthropic/claude-opus-5-5')

    def test_complex_slice_refuses_explicit_model(self):
        self.assertIn('--complex', self.prepare('--complex', '--model', 'provider/one-off', code=2))
        self.assertFalse(self.loop.exists())

    def test_stuck_review_round_launches_newest_fable(self):
        self.park()
        self.env['MODELS'] = FABLE_LISTING
        self.set_fix_rounds(3)
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.log.write_text('')
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'anthropic/claude-fable-5-2')
        self.assertIn('- Switch model: anthropic/claude-fable-5-2\n', self.loop.read_text())
        import loop_record
        self.assertEqual(loop_record.fields(self.loop.read_text())['Model'], 'anthropic/claude-fable-5-2')

    def test_stuck_round_asks_for_fix_round_when_newest_fable_is_limited(self):
        self.park('--model', 'openai-codex/gpt-6.2-sol')
        self.env['MODELS'] = FABLE_LISTING + '\nopenai-codex gpt-6.2-sol 128K'
        self.set_fix_rounds(3)
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({
            'anthropic/claude-fable-5-2': {'reason': CREDIT_ERROR, 'until': None}}))
        self.slots()
        self.env['GRANT_AFTER_ASK'] = json.dumps(dict(running=0, granted=[
            dict(ticket='demo-1', job='fix_round', expires='2099-01-01T00:00:00Z', id=42)]))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.log.write_text('')
        self.cli('round', 'demo-1', '--from', source)
        self.assertIn('anthropic/claude-fable-5-2 is limited; round stays on openai-codex/gpt-6.2-sol', self.stderr)
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'fix_round', '--json'],
                                             ['redeem', 'demo-1', 'fix_round', '42', '--json']])
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.2-sol')

    def test_stuck_round_uses_first_unlimited_fallback_when_recorded_model_is_limited(self):
        self.park('--model', 'anthropic/claude-haiku-5-5')
        self.env['MODELS'] = FABLE_LISTING + '\n' + GPT_LISTING
        self.set_fix_rounds(3)
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({
            model: {'reason': 'Error: 429', 'until': None}
            for model in ('anthropic/claude-fable-5-2', 'anthropic/claude-haiku-5-5')}))
        self.slots()
        self.grants(('demo-1', 'fix_round', '2099-01-01T00:00:00Z'))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.log.write_text('')
        self.cli('round', 'demo-1', '--from', source)
        self.assertIn('anthropic/claude-fable-5-2 is limited; round uses fallback anthropic/claude-sonnet-5-5',
                      self.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'anthropic/claude-sonnet-5-5')

    def test_stuck_round_refuses_when_all_candidates_are_limited(self):
        self.park()
        self.env['MODELS'] = FABLE_LISTING + '\n' + GPT_LISTING
        self.set_fix_rounds(3)
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({
            model: {'reason': 'Error: 429', 'until': None} for model in (
                'anthropic/claude-fable-5-2', 'anthropic/claude-haiku-5-5',
                'anthropic/claude-sonnet-5-5', 'anthropic/claude-opus-5-5', 'openai-codex/gpt-6.2-sol',
                'claude:claude-haiku-5-5', 'claude:claude-sonnet-5-5')}))
        self.slots()
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        before = self.loop.read_bytes()
        self.log.write_text('')
        error = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertEqual(error.count('docket question new --ticket demo-1'), 1)
        self.assertIn('no unlimited fallback', error)
        self.assertEqual(self.slot_calls(), [])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertEqual(self.loop.read_bytes(), before)

    def stopped_step_up(self):
        self.park()
        self.env['MODELS'] = FABLE_LISTING + '\n' + GPT_LISTING
        self.set_fix_rounds(3)
        self.slots()
        self.grants(('demo-1', 'step_up', '2099-01-01T00:00:00Z'))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.env['GET'] = json.dumps(dict(state='live', turn=1,
                                          status=dict(app='pi', state='error', msg=CREDIT_ERROR)))
        self.assertIn('usage limit on anthropic/claude-fable-5-2 at startup (t10)',
                      self.cli('round', 'demo-1', '--from', source, code=1))

        self.log.write_text('')
        self.env.update(ADDRESS='t11', GET='{"state":"live","status":{"state":"working"},"turn":1}',
                        READY='[{"id":"demo-1","pickup":"granted"}]')

    def test_restart_recovers_a_stopped_step_up_with_its_outstanding_grant(self):
        self.stopped_step_up()
        self.assertEqual(self.cli('restart', 'demo-1'), 't11')
        redeem = ['redeem', 'demo-1', 'step_up', '42', '--json']
        self.assertEqual(self.slot_calls(), [redeem])
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertLess(self.calls.index(['docket', 'slot', *redeem]), self.calls.index(run))
        self.assertIn('docket.launch=42', run)
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.2-sol')
        recovery, = [row for row in self.logged() if row.get('event') == 'recovery']
        self.assertEqual(recovery['outcome'], 'resume')
        self.assertIn('t10 -> t11', recovery['evidence'])
        self.assertFalse((self.docs/'brief-r3.md').exists())

    def test_step_up_recovery_redeems_an_enforced_grant_for_its_original_job(self):
        self.stopped_step_up()
        self.enforced_grant('step_up')
        self.assertEqual(self.cli('restart', 'demo-1'), 't11')
        self.assertIn(['redeem', 'demo-1', 'step_up', '42', '--json'], self.slot_calls())
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('docket.launch=42', run)
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.2-sol')

    def stopped_step_up_after_confirmed_startup(self):
        self.park()
        self.env['MODELS'] = FABLE_LISTING + '\n' + GPT_LISTING
        self.set_fix_rounds(3)
        self.slots()
        self.grants(('demo-1', 'step_up', '2099-01-01T00:00:00Z'))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.env['GET'] = '{"state":"live","status":{"app":"pi","state":"working"},"turn":0}'
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't10')
        loop = self.loop.read_text()
        self.assertIn('- Startup: state=live status=working turn=0\n', loop)
        self.assertNotIn('- Check launch:', loop)
        self.assertFalse((self.docs/'report-r2.md').exists())
        # Keep a different base pin so recovery must honor the round's switch.
        self.loop.write_text(loop.replace('- Model: anthropic/claude-fable-5-2\n',
                                          '- Model: openai-codex/gpt-6.2-sol\n', 1))
        self.log.write_text('')
        self.env.update(ADDRESS='t11', GET='{"state":"live","status":{"state":"working"},"turn":1}',
                        READY='[{"id":"demo-1","pickup":"granted"}]')
        self.enforced_grant('step_up')

    def test_step_up_recovery_uses_credit_mark_after_confirmed_startup(self):
        self.stopped_step_up_after_confirmed_startup()
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({
            model: {'reason': CREDIT_ERROR, 'until': None} for model in (
                'anthropic/claude-fable-5-2', 'anthropic/claude-haiku-5-5',
                'anthropic/claude-sonnet-5-5', 'anthropic/claude-opus-5-5')}))
        self.assertEqual(self.cli('restart', 'demo-1'), 't11')
        self.assertIn(['redeem', 'demo-1', 'step_up', '42', '--json'], self.slot_calls())
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.2-sol')
        recovery, = [row for row in self.logged() if row.get('event') == 'recovery']
        self.assertEqual(recovery['outcome'], 'resume')
        self.assertIn('t10 -> t11', recovery['evidence'])

    def test_step_up_recovery_refuses_unmarked_model_after_confirmed_startup(self):
        self.stopped_step_up_after_confirmed_startup()
        before = self.loop.read_bytes()
        error = self.cli('restart', 'demo-1', code=2)
        self.assertIn('slot granted to step_up, not resume', error)
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertEqual(self.slot_calls(), [])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertFalse(any(row.get('event') == 'recovery' for row in self.logged()))

    def test_failed_step_up_recovery_does_not_retry_on_the_same_brief(self):
        self.stopped_step_up()
        self.env['GET'] = '{"state":"finished","turn":0}'
        self.assertIn('startup unconfirmed for t11', self.cli('restart', 'demo-1', code=1))
        before = self.loop.read_bytes()
        self.log.write_text('')
        error = self.cli('restart', 'demo-1', code=2)
        self.assertIn('step-up recovery already attempted; inspect stopped build: hc get t11', error)
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertEqual(self.slot_calls(), [])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_stuck_round_switches_live_build_to_newest_fable_before_sending(self):
        self.live_build('idle')
        self.env.update(MODELS=FABLE_LISTING,
                        SCREEN='───── /tmp ─\n─────\nCurrent model: anthropic/claude-sonnet-5-5',
                        AFTER_MODEL='───── /tmp ─\n─────\nCurrent model: anthropic/claude-fable-5-2')
        self.set_fix_rounds(3)
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual(self.typed_texts(), ['/model anthropic/claude-fable-5-2'])
        self.assertIn(['hc', 'send', 't9', self.prompt(self.docs/"brief-r2.md")], self.calls)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_round_below_three_fix_rounds_keeps_the_live_model(self):
        self.live_build('idle')
        self.env.update(MODELS=FABLE_LISTING, SCREEN='───── /tmp ─\n─────\nCurrent model: anthropic/claude-sonnet-5-5')
        self.set_fix_rounds(2)
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual(self.typed_texts(), [])
        self.assertIn(['hc', 'send', 't9', self.prompt(self.docs/"brief-r2.md")], self.calls)

    def credit_build(self, *prep):
        self.prepare(*prep)
        self.fill()
        self.cli('start', 'demo-1')
        self.log.write_text('')
        model = re.search(r'^- Model: anthropic/(.+)$', self.loop.read_text(), re.M)[1]
        import textwrap
        self.env.update(GET=json.dumps(dict(state='live', status=dict(app='pi', state='error'), turn=4,
                                            labels=dict(ticket='demo-1'), cwd=str(self.tree), name='demo-1-build')),
                        MODELS=GPT_LISTING,
                        SCREEN='\n'.join(textwrap.wrap(CREDIT_ERROR, 96))
                        + '\nIf this looks like a pi bug, use /bug to send a report to the developers.'
                        + f'\n───── /tmp ─\n─────\n49K (18.0%)    (anthropic) {model} • medium')
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))

    def test_credit_error_limits_all_anthropic_models_and_switches_to_sol(self):
        self.credit_build()
        self.env['AFTER_MODEL'] = '───── /tmp ─\n─────\nCurrent model: openai-codex/gpt-6.2-sol'
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_texts(), ['/model openai-codex/gpt-6.2-sol'])
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        self.assertEqual(sorted(marks), ['anthropic/claude-haiku-5-5', 'anthropic/claude-opus-5-5',
                                         'anthropic/claude-sonnet-5-5'])
        self.assertTrue(all(mark == dict(reason=CREDIT_ERROR, until=None) for mark in marks.values()))
        self.assertIn('- Fallback model: openai-codex/gpt-6.2-sol\n', self.loop.read_text())
        # New launches go on with Sol, and complex slices with Astra.
        self.env.update(ADDRESS='t10', GET='{"state":"live","status":{"state":"working"},"turn":1}',
                        READY='[{"id":"demo-2","pickup":"unclaimed"}]', CAPACITY='{"running":0,"next":["demo-2"]}')
        self.cli('prepare', 'demo-2', '--name', 'demo-2-next', '--branch', 'feat/next')
        self.assertIn('- Model: openai-codex/gpt-6.2-sol\n', (self.repo/'builds/demo-2/loop.md').read_text())
        self.cli('prepare', 'demo-3', '--name', 'demo-3-hard', '--branch', 'feat/hard', '--complex')
        self.assertIn('- Model: openai-codex/gpt-6.3-astra\n', (self.repo/'builds/demo-3/loop.md').read_text())

    def test_credit_error_in_a_complex_build_switches_to_astra(self):
        self.credit_build('--complex')
        self.env['AFTER_MODEL'] = '───── /tmp ─\n─────\nCurrent model: openai-codex/gpt-6.3-astra'
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_texts(), ['/model openai-codex/gpt-6.3-astra'])
        self.assertIn('- Fallback model: openai-codex/gpt-6.3-astra\n', self.loop.read_text())

    def sol_round(self, fix_rounds, *, live=True):
        self.set_builder('pi', 'openai-codex/gpt-6.2-sol')
        if live:
            self.live_build('idle')
            self.env.update(SCREEN='───── /tmp ─\n─────\nCurrent model: openai-codex/gpt-6.2-sol',
                            AFTER_MODEL='───── /tmp ─\n─────\nCurrent model: openai-codex/gpt-6.3-astra')
        else:
            self.park()
            self.log.write_text('')
        self.env['MODELS'] = GPT_LISTING
        self.set_fix_rounds(fix_rounds)
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        return source

    def test_sol_build_second_fix_round_switches_live_build_to_astra(self):
        source = self.sol_round(1)
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual(self.typed_texts(), ['/model openai-codex/gpt-6.3-astra'])
        self.assertIn(['hc', 'send', 't9', self.prompt(self.docs/"brief-r2.md")], self.calls)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        import loop_record
        self.assertEqual(loop_record.fields(self.loop.read_text())['Model'], 'openai-codex/gpt-6.3-astra')

    def test_sol_build_first_fix_round_stays_on_sol(self):
        source = self.sol_round(0)
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual(self.typed_texts(), [])
        self.assertIn(['hc', 'send', 't9', self.prompt(self.docs/"brief-r2.md")], self.calls)

    def test_stopped_sol_build_second_fix_round_launches_on_astra(self):
        source = self.sol_round(1, live=False)
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.3-astra')

    def test_sol_step_up_stays_on_sol_while_astra_is_limited(self):
        source = self.sol_round(1)
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({'openai-codex/gpt-6.3-astra': {'reason': 'Error: 429', 'until': None}}))
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual(self.typed_texts(), [])
        self.assertIn(['hc', 'send', 't9', self.prompt(self.docs/"brief-r2.md")], self.calls)

    def test_model_show_prints_fallback_complex_and_step_up(self):
        self.env.update(TERMINALS='[]')
        shown = self.cli('model', 'show')
        self.assertIn('Fallback: anthropic/claude-haiku-5-5, anthropic/claude-sonnet-5-5, '
                      'anthropic/claude-opus-5-5, openai-codex/gpt-6.2-sol, claude:claude-haiku-5-5, '
                      'claude:claude-sonnet-5-5\n', shown + '\n')
        self.assertIn('Complex: anthropic/claude-opus-5-5, fallback openai-codex/gpt-6.3-astra', shown)
        self.assertIn('Step-up: openai-codex/gpt-6.2-sol -> openai-codex/gpt-6.3-astra at fix round 2', shown)

    def test_stuck_review_refuses_without_a_listed_fable(self):
        self.park()
        self.env['MODELS'] = 'provider model context\nanthropic claude-sonnet-5-5 1M'
        self.set_fix_rounds(3)
        source = self.root/'findings.md'
        source.write_text('## This round\nFix again.')
        self.log.write_text('')
        error = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertIn('no fable model', error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_restart_without_model_uses_factory_builder(self):
        self.failed_start(prep=())
        self.set_builder('pi', 'openai-codex/gpt-6.1-sol')
        self.assertEqual(self.cli('restart', 'demo-1'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'openai-codex/gpt-6.1-sol')
        self.assertIn('- Restart model: openai-codex/gpt-6.1-sol\n', self.loop.read_text())

    def test_model_show_live_builds(self):
        def build(ticket, model, **labels):
            return dict(state='live', labels=dict(ticket=ticket, **labels),
                        argv=['env', 'DEVSERVE_OWNER=test', 'pi', '--model', model, 'Read brief'])
        details = {'t1': build('a-1', 'first/one'), 't2': build('b-2', 'second/two'),
                   't4': build('c-3', 'ignore/chat', role='issue-chat'),
                   't5': build('d-4', 'ignore/test', scratch='1'),
                   't6': dict(state='live', labels={}, argv=['bash'])}
        self.env['DETAILS'] = json.dumps(details)
        self.env['TERMINALS'] = json.dumps([dict(address=a, state='live') for a in details]
                                           + [dict(address='t7', state='finished'),
                                              dict(address='t8', state='live')])
        shown = self.cli('model', 'show')
        self.assertEqual(shown, self.cli('model'))
        self.assertIn('Default: anthropic/claude-haiku-5-5', shown)
        self.assertIn('a-1 t1 first/one', shown)
        self.assertIn('b-2 t2 second/two', shown)
        self.assertNotIn('ignore/', shown)

    def assert_go_launches(self, expected='test-model', *pin):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.assertEqual(self.go(*pin, '--from', source).splitlines()[-1], 't9')
        self.assertIn(f'- Model: {expected}\n', self.loop.read_text())
        self.assertNotIn('<<FILL:', self.brief.read_text())
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', expected])
        self.assertEqual(self.first_prompt(), self.prompt(self.brief))

    def test_first_prompt_starts_with_worker_body_then_brief_without_repeating_rules(self):
        self.assert_go_launches('first/model', '--model', 'first/model')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        prompt = self.first_prompt()
        body = self.worker_body()
        self.assertTrue(prompt.startswith(body + '\n\nRead '))
        brief = self.brief.read_text()
        self.assertIn('## This build\n- Ticket: demo-1\n', brief)
        for rule in re.findall(r'(?m)^- (.{40,})$', body):
            self.assertNotIn(rule, brief)
            self.assertEqual(prompt.count(rule), 1)
        self.assertNotIn('## Standing rules', brief)
        self.assertNotIn('## Build loop', brief)
        self.assertNotIn('## Report back', brief)

    def test_go_checks_provider_before_prepare(self):
        for listing in ('', 'No models matching "missing"', 'provider model\nother missing-model'):
            self.env['MODELS'] = listing
            error = self.go('--model', 'missing/model', '--from', self.root/'fills.md', code=2)
            self.assertIn('missing', error)
            self.assertIn('choose another model', error)
            self.assertIn(['pi', '--list-models', 'missing'], self.calls)
            self.assertFalse(self.tree.exists() or self.loop.exists())
            self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_a_missing_default_program_stops_before_anything_is_created(self):
        worker = self.factory/'workers/builder/worker.md'
        worker.write_text(worker.read_text().replace('type: pi', 'type: claude').replace(
            'model: anthropic/claude-haiku-5-5', 'model: claude-sonnet-5-6'))
        (self.root/'claude').unlink()
        self.env['PATH'] = f'{self.root}:/usr/bin:/bin'
        for error in (self.prepare(code=2), self.go('--from', self.root/'fills.md', code=2)):
            self.assertIn('claude is not on PATH for the default claude:claude-sonnet-5-6; name a model with --model', error)
            self.assertFalse(self.tree.exists() or self.loop.exists())
        self.prepare('--model', 'first/model')

    def test_start_and_restart_check_provider(self):
        self.prepare('--model', 'first/model')
        self.fill()
        self.env['MODELS'] = ''
        self.unchanged('start', 'choose another model')
        del self.env['MODELS']
        self.cli('start', 'demo-1')
        self.env['MODELS'] = 'first model'
        before = self.loop.read_text()
        error = self.cli('restart', 'demo-1', '--model', 'second/model', code=2)
        self.assertIn('second', error)
        self.assertEqual(before, self.loop.read_text())
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def test_start_uses_latest_recorded_model_switch(self):
        self.env['MODELS'] = GPT_LISTING
        self.prepare()
        self.assertIn('- Model: anthropic/claude-haiku-5-5\n', self.loop.read_text())
        self.fill()
        update = SCRIPT.with_name('loop_record.py')
        for model in ('anthropic/claude-sonnet-5-5', 'anthropic/claude-opus-5-5'):
            subprocess.run([sys.executable, update, 'update', 'demo-1', '--model', model],
                           env=self.env, cwd=self.repo, check=True, capture_output=True, timeout=10)
        self.cli('start', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'anthropic/claude-opus-5-5')

    def test_start_skips_limited_prepared_model(self):
        self.env['MODELS'] = GPT_LISTING
        self.prepare('--model', 'anthropic/claude-sonnet-5-5')
        self.fill()
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        marks = {'anthropic/claude-sonnet-5-5': dict(reason='usage limit', until=None)}
        (state/'limited.json').write_text(json.dumps(marks))
        self.cli('start', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'anthropic/claude-opus-5-5')
        self.assertEqual(self.events(), [('fallback', 'prepare')])
        self.assertEqual(self.stages()[-1], ('prepare', 'build', 'allowed'))
        self.assertEqual(json.loads((state/'limited.json').read_text()), marks)

    def test_go_explicit_model_still_overrides_limit_for_that_launch(self):
        self.env['MODELS'] = GPT_LISTING
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        model = 'anthropic/claude-sonnet-5-5'
        (state/'limited.json').write_text(json.dumps({model: dict(reason='usage limit', until=None)}))
        self.assert_go_launches(model, '--model', model)
        self.assertEqual(self.events(), [])

    def test_unrunnable_pi_warns_without_blocking(self):
        self.prepare()
        self.fill()
        (self.root/'pi').unlink()
        (self.root/'git').symlink_to(shutil.which('git'))
        self.env['PATH'] = str(self.root)
        result = subprocess.run([sys.executable, SCRIPT, 'start', 'demo-1'], env=self.env,
                                cwd=self.repo, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('cannot run pi', result.stderr)
        self.assertEqual(result.stdout.strip(), 't9')

    def test_go_stops_at_fill(self):
        source = self.root/'fills.md'
        source.write_text('## Goal\nonly this')
        error = self.go('--from', source, code=2)
        for part in ('missing:', 'fill demo-1 --from', 'start demo-1'):
            self.assertIn(part, error)
        self.assertTrue(self.tree.exists())
        self.assertFalse(any(c[:2] == ['docket', 'capacity'] for c in self.calls))
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_fill_then_start(self):
        self.prepare()
        sections = dict(self.sections(), Design=NONE)
        expected = self.brief.read_text()
        for key, value in sections.items():
            expected = expected.replace(f'<<FILL: {key}>>', value)
        self.fill_from(sections)
        self.assertEqual(self.brief.read_text(), expected)
        self.assertIn('no blanks', self.fill_from(sections, code=2))
        self.assertIn('t9', self.cli('start', 'demo-1'))

    def test_fill_refuses_bad_sections_without_writing(self):
        self.prepare()
        original = self.brief.read_bytes()
        sections = self.sections()
        missing = sections.copy()
        del missing['Goal']
        for data, reasons in [(missing, ['missing: Goal']), (dict(sections, Extra='x'), ['unknown: Extra']),
                              (dict(missing, Extra='x'), ['missing: Goal', 'unknown: Extra']),
                              (dict(sections, Goal='  '), ['missing: Goal']),
                              (dict(sections, Goal='x\n## Goal\ny'), ['duplicate: Goal'])]:
            with self.subTest(reasons=reasons):
                error = self.fill_from(data, code=2)
                self.assertEqual(self.brief.read_bytes(), original)
                for reason in reasons:
                    self.assertIn(reason, error)

    def test_fill_preserves_body_line_endings_and_private_mode(self):
        self.prepare()
        self.brief.chmod(0o600)
        sections = dict(self.sections(), Goal='first\r\nsecond')
        self.fill_from(sections)
        self.assertEqual(self.brief.stat().st_mode & 0o777, 0o600)
        self.assertIn(b'first\r\nsecond\n', self.brief.read_bytes())

    def test_fill_self(self):
        self.prepare('--self', '--design', 'none')
        self.assertIn('coordinator', self.fill_from({}, code=2))
        self.assertFalse(self.brief.exists())

    def test_first_launch_ignores_tickets_outside_the_build_or_ready_queue(self):
        self.prepare('--also', 'demo-2', 'demo-3', 'demo-4')
        self.fill()
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='unclaimed'),
                                        dict(id='demo-2', pickup='building'),
                                        dict(id='demo-3', pickup='unclaimed'),
                                        dict(id='demo-5', pickup='unclaimed')])
        self.cli('start', 'demo-1')
        self.assertEqual([c for c in self.calls if c[:3] == ['hc', 'get', 't9'] or c[:2] == ['docket', 'update']], [
            ['hc', 'get', 't9', '--json'],  # pin the model, then send the brief
            ['hc', 'get', 't9', '--json'],
            ['docket', 'update', 'demo-1', '--status', 'in_progress'],
            ['docket', 'update', 'demo-3', '--status', 'in_progress'],
        ])

    def test_main_checkout_busy_before_prepare_and_start(self):
        import fcntl
        lock = os.open(self.repo/'.git/objects', os.O_RDONLY)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('checkout lock busy', self.prepare(code=2))
            self.assertFalse(self.tree.exists())
            fcntl.flock(lock, fcntl.LOCK_UN)
            self.prepare()
            self.fill()
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('checkout lock busy', self.cli('start', 'demo-1', code=2))
            self.assertFalse(any(call[:2] == ['hc','run'] for call in self.calls))
        finally:
            os.close(lock)

    def test_scope_rejects_stray_before_creating_build(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.assertIn('demo-2', self.prepare('--also', 'demo-2', code=2))
        self.env['PARENT'] = 'demo-b'
        self.assertIn('demo-1', self.prepare(code=2))
        self.assertFalse(self.tree.exists())

    def test_scope_registration(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.prepare()
        self.fill()
        self.env.update(CHECK_LOCK='1', PARENT='demo-b')
        self.unchanged('start', 'demo-1')
        self.env.update(PARENT='demo-nested', CAPACITY='{"running":1,"next":[],"status":"limit reached"}')
        self.unchanged('start', 'limit reached')
        self.assertFalse(any(c[:2] == ['hc','run'] for c in self.calls))
        del self.env['CAPACITY']
        self.cli('start', 'demo-1')
        self.assertIn(['docket','ready','--go','--scope','demo-a','--json'], self.calls)
        run, = [c for c in self.calls if c[:2] == ['hc','run']]
        self.assertIn('scope=demo-a', run)
        self.assertIn('ticket=demo-1', run)

    def test_scope_loss_does_not_widen_prepared_build(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.prepare()
        self.fill()
        del self.env['OWN']
        self.unchanged('start', 'scope changed')

    def test_repo_scope_changes_after_prepare(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env['PEER'] = 'demo-b'
        self.unchanged('start', 'demo-2')
        self.env['PEER'] = 'demo-a'
        self.unchanged('start', 'demo-1')
        self.assertFalse(any(c[:2] == ['hc','run'] for c in self.calls))

    def test_repo_scope_launch_for_uncovered_initiative(self):
        self.env['PEER'] = 'demo-b'
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        self.assertIn(['docket','ready','--go','--scope','repo','--json'], self.calls)
        run, = [c for c in self.calls if c[:2] == ['hc','run']]
        self.assertFalse(any(arg.startswith('scope=') for arg in run))

    def test_brief_stops_only_own_processes_by_pid(self):
        self.prepare()
        self.assertNotIn('Stop only', self.brief.read_text())
        self.assertIn('- Stop only processes you started, by the PID you recorded when starting them. Never `pkill`, `killall` or any kill by name or pattern: it can stop other sessions\' servers and gate runs.', self.worker_body().splitlines())

    def test_edit_tool_rule_is_in_worker_body_once(self):
        self.prepare()
        rule = ('- Create and change files with the edit or write tool, not heredocs, `cat >>`, `tee` or `sed -i` '
                'in a compound command: the guard refuses writes it can\'t place.')
        self.assertEqual(self.worker_body().splitlines().count(rule), 1)
        self.assertNotIn('Create and change files', self.brief.read_text())

    def assert_no_github_credentials(self, run, harness):
        # hc gets its environment from the core, not the launch.py process.
        # Seed the environment at the captured command boundary and run the real env wrapper.
        tokens = ('GH_TOKEN', 'GITHUB_TOKEN', 'GH_ENTERPRISE_TOKEN', 'GITHUB_ENTERPRISE_TOKEN',
                  'SSH_AUTH_SOCK')
        inherited = dict(self.env, **dict.fromkeys(tokens, 'fixture'), GH_CONFIG_DIR=str(self.root),
                         GIT_CONFIG_PARAMETERS="'credential.helper=!fixture'", GIT_TERMINAL_PROMPT='1',
                         GIT_ASKPASS='echo')
        wrapper = run[run.index('--') + 1:run.index(harness)]
        env = json.loads(subprocess.check_output(
            [*wrapper, sys.executable, '-c', 'import json, os; print(json.dumps(dict(os.environ)))'],
            text=True, env=inherited))
        self.assertFalse(set(tokens) & env.keys())
        gh_dir = Path(env['GH_CONFIG_DIR'])
        self.assertNotEqual(gh_dir, self.root)
        self.assertEqual(list(gh_dir.iterdir()), [])
        self.assertEqual(env['DEVSERVE_OWNER'], 'demo-1-build')
        self.assertEqual(env['HOME'], inherited['HOME'])
        self.assertEqual(env['GIT_TERMINAL_PROMPT'], '0')
        ssh = shlex.split(env['GIT_SSH_COMMAND'])
        for flag in ('IdentityFile=none', 'IdentityAgent=none', 'IdentitiesOnly=yes', 'BatchMode=yes'):
            self.assertIn(flag, ssh)
        self.assertEqual(ssh[ssh.index('-F') + 1], os.devnull)
        git = subprocess.run(
            ['git', '-C', self.tree, 'credential', 'fill'], input='protocol=https\nhost=github.com\n\n',
            text=True, capture_output=True, env=env)
        self.assertNotEqual(git.returncode, 0)
        self.assertIn('terminal prompts disabled', git.stderr)
        self.assertEqual(git.stdout, '')
        return gh_dir

    def test_start_isolates_github_credentials(self):
        self.prepare()
        self.fill()
        self.git('config', '--local', 'credential.https://github.com.helper',
                 '!f() { echo username=fixture; echo password=fixture; }; f', cwd=self.tree)
        self.cli('start', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assert_no_github_credentials(run, 'pi')

    def test_two_ticket_start(self):
        self.prepare('--also', 'demo-2', '--model', 'provider/test')
        self.assertIn('demo-2', self.brief.read_text())
        self.assertNotIn('docket update', self.brief.read_text())
        self.assertIn('Do not change ticket status', self.worker_body())
        self.assertNotIn('Do not change ticket status', self.brief.read_text())
        self.fill()
        self.assertIn('t9', self.cli('start', 'demo-1'))
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[:run.index('--') + 2],
                         ['hc', 'run', '--bg', '--outlive-parent', '--json', '--name', 'demo-1-build',
                          '--cwd', str(self.tree), '--label', 'ticket=demo-1', '--label', 'herdr.space=demo-1-build',
                          '--', 'env'])
        self.assertEqual(run[run.index('pi'):], ['pi', '--model', 'provider/test'])
        self.assertIn(['docket', 'hold', 'demo-2', '--reason', 'Built in the same build as demo-1',
                       '--waits-on', 'demo-1'], self.calls)
        self.assertIn('Terminal: t9', self.loop.read_text())
        self.assertIn('working', self.loop.read_text())

    def refuse_start(self):
        self.cli('start', 'demo-1', code=2)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_start_without_prepare_says_what_to_run(self):
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn('no build prepared for demo-1', error)
        self.assertIn('launch.py prepare', error)
        self.assertNotIn('Errno', error)

    def test_go_self_claims_unclaimed_tickets(self):
        # sk-73e: a self build left its ticket open, so the stalled-Go hook blocked.
        self.env['TICKET_STATUSES'] = json.dumps({'demo-1': 'open'})
        self.assertEqual(self.go('--self', '--design', 'none').strip(), str(self.tree))
        self.assertEqual([c for c in self.calls if c[:2] == ['docket', 'update']],
                         [['docket', 'update', 'demo-1', '--status', 'in_progress']])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_go_self_claims_a_granted_ticket(self):
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='granted', status='open')])
        self.env['TICKET_STATUSES'] = json.dumps({'demo-1': 'open'})
        self.go('--self', '--design', 'none')
        self.assertEqual([c for c in self.calls if c[:2] == ['docket', 'update']],
                         [['docket', 'update', 'demo-1', '--status', 'in_progress']])

    def test_go_self_leaves_a_claimed_ticket_alone(self):
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='granted', status='in_progress')])
        self.env['TICKET_STATUSES'] = json.dumps({'demo-1': 'in_progress'})
        self.go('--self', '--design', 'none')
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))

    def test_go_self_claims_an_open_sibling_outside_ready(self):
        self.env['TICKET_STATUSES'] = json.dumps({'demo-2': 'open'})
        self.go('--self', '--also', 'demo-2', 'demo-3', '--design', 'none')
        self.assertEqual([c for c in self.calls if c[:2] == ['docket', 'update']],
                         [['docket', 'update', 'demo-2', '--status', 'in_progress']])

    def test_prepare_self_does_not_claim(self):
        self.env['TICKET_STATUSES'] = json.dumps({'demo-1': 'open'})
        self.prepare('--self', '--design', 'none')
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))

    def test_self_cannot_start(self):
        self.assertEqual(self.prepare('--self', '--design', 'none'), str(self.tree))
        self.assertIn('- Design: ' + NONE, self.loop.read_text())
        self.assertFalse(self.brief.exists())
        self.assertIn('- Author: coordinator\n', self.loop.read_text())
        self.assertNotIn('Terminal:', self.loop.read_text())
        self.unchanged('round', 'coordinator')
        self.assertIn('coordinator', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def self_wip(self):
        # A coordinator --self build with a commit and an uncommitted edit, claimed by go --self.
        self.assertEqual(self.go('--self', '--design', 'none').strip(), str(self.tree))
        (self.tree/'work.txt').write_text('committed\n')
        self.git('add', 'work.txt', cwd=self.tree)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'wip', cwd=self.tree)
        (self.tree/'work.txt').write_text('committed\nuncommitted\n')
        self.env.update(MODELS='anthropic claude-haiku-5-5 200K', READY=json.dumps([CLAIM]))
        self.log.write_text('')
        return dict(head=self.git('rev-parse', 'HEAD', cwd=self.tree),
                    status=self.git('status', '--porcelain', cwd=self.tree),
                    diff=self.git('diff', cwd=self.tree))

    def brief_source(self, design=NONE):
        template = (SCRIPT.parents[1] / 'brief-template.md').read_text()
        source = self.root / 'fills.md'
        source.write_text('\n'.join(f'## {name}\n{design if name == "Design" else name + " filled"}'
                                   for name in re.findall(r'<<FILL: (.*?)>>', template)))
        return source

    def test_brief_turns_self_build_into_a_started_build_in_place(self):
        before = self.self_wip()
        self.cli('brief', 'demo-1', '--from', self.brief_source(), '--model', 'anthropic/claude-haiku-5-5')
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertIn('herdr.space=demo-1-build', run)
        i = run.index('pi')
        self.assertEqual(run[i:i + 3], ['pi', '--model', 'anthropic/claude-haiku-5-5'])
        loop = self.loop.read_text()
        self.assertNotIn('Author: coordinator', loop)
        for field in ('- Harness: pi\n', '- Model: anthropic/claude-haiku-5-5\n', '- Brief: ', '- Report: '):
            self.assertIn(field, loop)
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), before['head'])
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), before['status'])
        self.assertEqual(self.git('diff', cwd=self.tree), before['diff'])
        self.assertIn('work in progress', self.brief.read_text())

    def test_plain_self_build_still_refuses_start(self):
        self.self_wip()
        self.assertIn('coordinator change: no build brief', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_brief_refuses_while_a_terminal_runs_in_the_worktree(self):
        self.self_wip()
        self.env['TERMINALS'] = json.dumps([dict(address='t9', name='other', state='live', cwd=str(self.tree))])
        before = self.loop.read_bytes()
        self.assertIn('worktree in use', self.cli('brief', 'demo-1', '--from', self.brief_source(),
                                                 '--model', 'anthropic/claude-haiku-5-5', code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse(self.brief.exists())

    def test_brief_refuses_a_build_that_was_not_self(self):
        self.prepare()
        before = self.loop.read_bytes()
        self.assertIn('not a --self build', self.cli('brief', 'demo-1', '--from', self.brief_source(), code=2))
        self.assertEqual(self.loop.read_bytes(), before)

    def docket_loops(self):
        # Read loop state as docket does (DOCKET_LOOP), not the legacy parse.
        self.env['DOCKET_LOOP'] = '1'

    def test_brief_self_build_under_docket_coordinator_state(self):
        self.docket_loops()
        before = self.self_wip()
        self.cli('brief', 'demo-1', '--from', self.brief_source(), '--model', 'anthropic/claude-haiku-5-5')
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertNotIn('Author: coordinator', self.loop.read_text())
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), before['head'])
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), before['status'])
        self.assertEqual(self.git('diff', cwd=self.tree), before['diff'])

    def test_brief_self_build_keeps_earlier_documents_as_earlier_rounds(self):
        # docket's --next names the next free pair after an earlier brief and report (-r2).
        self.docket_loops()
        self.self_wip()
        self.brief.write_text('earlier brief\n')
        earlier_report = self.docs / 'report.md'
        earlier_report.write_text('earlier report\n')
        self.env.update(BRIEF_SUFFIX='-r2', REPORT_SUFFIX='-r2')
        before = (self.brief.read_bytes(), earlier_report.read_bytes())
        next_brief = self.docs / 'brief-r2.md'
        self.assertEqual(self.cli('brief', 'demo-1', '--from', self.brief_source(),
                                  '--model', 'anthropic/claude-haiku-5-5'), str(next_brief))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn(str(next_brief), self.first_prompt())
        self.assertEqual((self.brief.read_bytes(), earlier_report.read_bytes()), before)
        loop = self.loop.read_text()
        self.assertIn('- Brief: ~/ticket repo/builds/demo-1/brief-r2.md\n', loop)
        self.assertIn('- Report: ~/ticket repo/builds/demo-1/report-r2.md\n', loop)
        self.assertNotIn(str(self.root), next_brief.read_text())

    def test_brief_refuses_when_docket_names_an_existing_document(self):
        # Guard: if docket ever hands back a name already on disk, nothing is written.
        self.docket_loops()
        self.self_wip()
        self.brief.write_text('earlier brief\n')
        before = self.loop.read_bytes()
        self.assertIn('existing build documents', self.cli('brief', 'demo-1', '--from', self.brief_source(),
                                                          '--model', 'anthropic/claude-haiku-5-5', code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertEqual(self.brief.read_text(), 'earlier brief\n')

    def test_docket_state_plain_self_build_still_refuses_start(self):
        self.docket_loops()
        self.self_wip()
        self.assertIn('coordinator change: no build brief', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_docket_state_brief_refuses_a_build_that_was_not_self(self):
        self.docket_loops()
        self.prepare()
        before = self.loop.read_bytes()
        self.assertIn('not a --self build', self.cli('brief', 'demo-1', '--from', self.brief_source(), code=2))
        self.assertEqual(self.loop.read_bytes(), before)

    def test_design_round(self):
        self.prepare()
        self.env.update(MARKED='demo-1', READY=json.dumps([
            dict(id='demo-1', pickup='needs_design', why='missing')]))
        template = self.brief.read_text()
        self.fill()
        self.cli('start', 'demo-1', code=2)
        self.brief.write_text(template)
        self.fill('Design round: mockups only')
        for remaining in (0, None, True):
            self.env['CAPACITY'] = json.dumps(dict(running=1, next=[], status='available', remaining=remaining))
            self.cli('start', 'demo-1', code=2)
        self.env['CAPACITY'] = json.dumps(dict(running=0, next=[], status='available', remaining=1))
        self.env['READY'] = self.env['READY'].replace('missing', 'pending')
        self.cli('start', 'demo-1', code=2)
        self.env['READY'] = self.env['READY'].replace('pending', 'missing')
        self.assertNotIn('Launch:', self.loop.read_text())
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertIn('- Design: Design round: mockups only', self.loop.read_text())

    def test_round_starts_after_a_finished_design_round(self):
        self.env['MARKED'] = 'demo-1'
        self.park(design='Design round: mockups only')
        self.env['TERMINALS'] = '[{"address":"t9","name":"demo-1-build","state":"finished"}]'
        source = self.root / 'findings.md'
        source.write_text('## This round\nRevise the mockups.')

        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't10')
        self.assertIn('## Design\nDesign round: mockups only\n', (self.docs / 'brief-r2.md').read_text())
        self.assertIn('- Design: Design round: mockups only\n', self.loop.read_text())
        self.assertEqual(self.docket_stage(), 'design')

    def test_round_sends_findings_to_an_idle_design_round(self):
        self.env['MARKED'] = 'demo-1'
        self.live_build('idle', design='Design round: mockups only')
        self.slots()
        self.grants(('demo-1', 'fix_round', '2099-01-01T00:00:00Z'))
        source = self.root / 'findings.md'
        source.write_text('## This round\nRevise the mockups.')

        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        brief = self.docs / 'brief-r2.md'
        self.assertIn('## Design\nDesign round: mockups only\n', brief.read_text())
        self.assertEqual([c for c in self.calls if c[:2] in (['hc', 'run'], ['hc', 'send'])],
                         [['hc', 'send', 't9', self.prompt(brief)]])

    def test_design_round_brief_names_evidence_path(self):
        self.prepare()
        text = self.brief.read_text()
        self.assertIn('- Main checkout (ticket repo): ~/ticket repo\n', text)
        self.assertIn('`<main checkout>/builds/<ticket>/evidence/design-pack.md`', self.worker_body())
        self.assertNotIn('under <main checkout>/builds/<ticket>/ ', self.worker_body())

    def test_launch_prompt_carries_question_file_fallback_once(self):
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        prompt = self.first_prompt()
        path = '<worktree>/builds/<ticket>/question.md'
        self.assertEqual(prompt.count(path), 1)
        self.assertIn(f'write the question to `{path}`', prompt)
        self.assertIn('send only `[<ticket> question] <path>`', prompt)
        self.assertIn('If the path-only send is refused too, stop and wait.', prompt)
        self.assertIn('For all other send refusals or failures', prompt)
        self.assertNotIn('question.md', self.brief.read_text())

    def test_round_requires_all_labels(self):
        self.env['MARKED'] = 'demo-1'
        self.prepare('--also', 'demo-2')
        self.fill('Design round: mockups only')
        self.assertIn('demo-2', self.cli('start', 'demo-1', code=2))
        self.assertNotIn('Launch:', self.loop.read_text())

    def test_self_round(self):
        args = ('--self', '--design', 'round')
        self.prepare(*args, code=2)
        self.env['MARKED'] = 'demo-1'
        self.prepare(*args)
        self.assertIn('- Design: Design round: mockups only', self.loop.read_text())
        self.assertIn('- Report:', self.loop.read_text())

    def test_specified(self):
        self.prepare()
        self.fill(SPECIFIED)
        self.refuse_start()
        self.env['MARKED'] = 'demo-1'
        self.refuse_start()
        self.env.update(MARKED='', SPECIFIED='demo-1')
        original = self.brief.read_text()
        self.brief.write_text(original.replace(SPECIFIED, NONE))
        self.refuse_start()
        self.brief.write_text(original)
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertIn(SPECIFIED + '\n> Align left.\n> Keep it blue.', self.brief.read_text())
        self.assertIn('- Design: ' + SPECIFIED, self.loop.read_text())
        self.assertFalse(any(c[:2] == ['docket', 'question'] for c in self.calls))

    def test_design_required(self):
        self.prepare()
        self.env['MARKED'] = 'demo-1'
        for section in ('', '## Design\nNone', '## Design\nApproved: demo-q-1', '## Design\n' + NONE):
            with self.subTest(section=section):
                self.brief.write_text('## Goal\nwork\n' + section + '\n## Done when\ntested')
                error = self.cli('start', 'demo-1', code=2)
                self.assertIn('pictured option', error)
                if 'Approved:' in section:
                    self.assertIn('TICKET QUESTION PROPOSAL OPTION', error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_design_approval(self):
        self.prepare()
        self.fill(LINE)
        self.env['QUESTION'] = json.dumps(QUESTION)
        self.refuse_start()  # unmarked
        self.env['MARKED'] = 'demo-1'
        self.env['QUESTION_EXIT'] = '1'
        self.refuse_start()
        del self.env['QUESTION_EXIT']
        for change in (dict(id='other'), dict(ticket='demo-epic'), dict(kind='choice'),
                       dict(status='open'), dict(answer='accept'), dict(answer={'pick': ['B']}),
                       dict(answer={'pick': ['Keep colour', 'B']}), dict(design_approved=False),
                       dict(design_approved=1), dict(proposal='b'*64), dict(approved_option='B'), None):
            with self.subTest(change=change):
                record = QUESTION.copy()
                if change:
                    record.update(change)
                else:
                    del record['design_approved']
                self.env['QUESTION'] = json.dumps(record)
                self.assertIn('pictured option', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.env['QUESTION'] = json.dumps(QUESTION)
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertIn('- Design: ' + LINE, self.loop.read_text())

    def test_verify_design(self):
        args = ('--self', '--design', LINE)
        gap = dict(subject='demo-1', item='option', reason='superseded')
        self.env.update(MARKED='demo-1', VERIFY_EXIT='1',
                        VERIFY=json.dumps(dict(version=1, complete=False, gaps=[gap])))
        refusal = self.prepare(*args, code=2)
        for value in gap.values():
            self.assertIn(value, refusal)
        self.env['VERIFY'] = json.dumps(dict(version=1, complete=True, gaps=[]))
        for status in ('1', '2'):
            self.env['VERIFY_EXIT'] = status
            self.prepare(*args, code=2)
        self.env['VERIFY_EXIT'] = '0'
        self.prepare(*args)
        self.assertIn(['docket', 'pull', 'verify-design', LINE, '--json'], self.calls)
        self.assertNotIn(['docket', 'question', 'show', 'demo-q-1', '--json'], self.calls)

    def test_named_design(self):
        question = dict(QUESTION, design_options={'Keep colour': {'badge': {'after': IMAGE}}})
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(question))
        self.prepare('--self', '--design', LINE)
        self.assertIn('- Design: ' + LINE, self.loop.read_text())

    def test_self_mixed_specified(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION), SPECIFIED='demo-2')
        args = ('--self', '--also', 'demo-2', 'demo-3', '--design', LINE, '--design', 'specified')
        self.prepare(*args, '--design', 'specified', code=2)
        self.prepare(*args, '--design', 'none')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [LINE, SPECIFIED, NONE])

    def test_self_design(self):
        self.assertIn('--design', self.prepare('--self', code=2))
        self.env.update(MARKED='demo-1 demo-2', QUESTION=json.dumps(QUESTION),
                        SECOND=json.dumps(QUESTION).replace('demo-1', 'demo-2').replace('demo-q-1', 'demo-q-2'))
        args = ('--self', '--also', 'demo-2', '--design')
        for value in ('none', 'demo-q-1', LINE):
            self.assertIn('pictured option', self.prepare(*args, value, code=2))
        self.assertFalse(self.tree.exists())
        second = LINE.replace('demo-1', 'demo-2').replace('demo-q-1', 'demo-q-2')
        self.prepare(*args, LINE, '--design', second)
        for line in (LINE, second):
            self.assertIn('- Design: ' + line, self.loop.read_text())

    def test_design_recorded_for_a_running_build(self):
        """A build launched as None whose ticket turns out visible takes the owner's pick."""
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        launched = self.loop.read_text()
        self.assertIn('- Design: ' + NONE, launched)
        self.env['QUESTION'] = json.dumps(QUESTION)
        # Unlabelled ticket, then every way the pick can fail to be the owner's current one.
        self.assertIn('must agree', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.env['MARKED'] = 'demo-1'
        for change in (dict(design_approved=False), dict(status='open'), dict(proposal='b' * 64),
                       dict(answer={'pick': ['B']}), dict(kind='choice')):
            with self.subTest(change=change):
                self.env['QUESTION'] = json.dumps(dict(QUESTION, **change))
                self.assertIn('pictured option', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.env['QUESTION'] = json.dumps(QUESTION)
        for value in ('none', 'round', NONE, 'Design round: mockups only', 'demo-q-1'):
            with self.subTest(value=value):
                self.cli('design', 'demo-1', '--design', value, code=2)
        self.assertEqual(self.loop.read_text(), launched)

        self.cli('design', 'demo-1', '--design', LINE)
        text = self.loop.read_text()
        self.assertEqual(re.findall(r'^- Design: *(.*)$', text, re.M), [LINE])
        self.assertIn('- Design replaced: ' + NONE, text)
        self.assertEqual(text.replace('- Design: ' + LINE + '\n', '').split('- Design replaced:')[0],
                         launched.replace('- Design: ' + NONE + '\n', ''))
        self.assertEqual(self.loop.stat().st_nlink, 1)
        # Same pick again changes nothing.
        self.cli('design', 'demo-1', '--design', LINE)
        self.assertEqual(self.loop.read_text(), text)

    def test_design_record_refuses_rounds_and_retired_builds(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.assertIn('no build', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.prepare('--self', '--design', 'round')
        before = self.loop.read_text()
        self.assertIn('design round', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.assertEqual(self.loop.read_text(), before)
        self.git('worktree', 'remove', self.tree)
        self.assertIn('retired', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.assertEqual(self.loop.read_text(), before)

    def test_blank(self):
        self.prepare()
        self.refuse_start()

    def test_undo_window_prevents_start_despite_capacity(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_undo"}]'
        self.unchanged('start', 'wait for the undo window to end')
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_held_despite_capacity(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"held"}]'
        self.assertIn('docket release', self.cli('start', 'demo-1', code=2))
        self.assertNotIn('Launch:', self.loop.read_text())
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_stopped_pickup_points_to_existing_build_before_availability_check(self):
        self.prepare()
        self.fill()
        self.env['LABEL'] = 'ticket=demo-1'
        for kind in ('turn_ended', 'build_blocked', 'build_error'):
            with self.subTest(kind=kind):
                self.env['READY'] = json.dumps([{'id': 'demo-1', 'pickup': kind}])
                self.env['STALLED'] = json.dumps({'tickets': [
                    {'id': 'other', 'accounted': {'kind': kind, 'terminal': 't2'}},
                    {'id': 'demo-1', 'accounted': {'kind': kind, 'terminal': 't7'}}]})
                error = self.cli('start', 'demo-1', code=2)
                self.assertIn('hc read t7', error)
                self.assertIn('no second build', error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_review_masks_terminal_use_ticket_label_or_explain_lookup(self):
        self.env['ISSUE_CHAT'] = '1'
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"turn_ended"}]'
        self.env['STALLED'] = '{"tickets":[{"id":"demo-1","accounted":{"kind":"in_review"}}]}'
        self.assertIn('hc ls --label ticket=demo-1', self.cli('start', 'demo-1', code=2))
        self.env['LABEL'] = 'ticket=demo-1'
        self.assertIn('hc read t8', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_missing_pickup(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"other","pickup":"unclaimed"}]'
        self.refuse_start()

    def test_unretired_self_change(self):
        self.prepare('--self', '--design', 'none')
        original = self.loop.read_bytes()
        self.cli('prepare', 'demo-1', '--name', 'demo-1-second', '--branch', 'feat/second', code=2)
        self.assertEqual(self.loop.read_bytes(), original)
        self.assertFalse((self.tree.parent/'demo-1-second').exists())

    def test_retirement_stopped_before_branch_removal(self):
        self.prepare('--self', '--design', 'none')
        original = self.loop.read_bytes()
        self.git('worktree', 'remove', self.tree)
        self.assertIn('inspect existing build', self.prepare('--self', '--design', 'none', branch='feat/second', code=2))
        self.assertEqual(self.loop.read_bytes(), original)
        self.assertFalse(self.tree.exists())

    def test_parked_despite_free_slots(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"status":"parked","running":1,"remaining":2,"next":[]}'
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn('demo-1: this project is parked; only the owner brings it back', error)
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['docket', 'hold']) for c in self.calls))

    def test_build_limit_refusal(self):
        self.prepare()
        self.fill()
        for status, remaining, advice in (
                ('global limit unset', None, 'owner must set the build limit'),
                ('limit reached', 0, 'wait for a running build to finish')):
            self.env['CAPACITY'] = json.dumps({'status': status, 'running': 1,
                                               'remaining': remaining, 'next': []})
            for pickup in ('waiting_for_slot', 'unclaimed'):
                with self.subTest(status=status, pickup=pickup):
                    self.env['READY'] = json.dumps([{'id': 'demo-1', 'pickup': pickup}])
                    error = self.cli('start', 'demo-1', code=2)
                    self.assertIn(status, error)
                    self.assertIn(advice, error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def slots(self, reply='{"state":"granted"}', code=0, err=''):
        self.env.update(SLOT='1', SLOT_REPLY=reply, SLOT_EXIT=str(code), SLOT_ERR=err)
        capacity = json.loads(self.env.get('CAPACITY', '{"running":0,"next":["demo-1"]}'))
        self.env['CAPACITY'] = json.dumps({'granted': [], **capacity})

    def slot_calls(self):
        return [c[2:] for c in self.calls if c[:2] == ['docket', 'slot'] and c[2:] != ['--help']]

    def test_new_start_refuses_free_capacity_without_grant(self):
        self.prepare()
        self.fill()
        self.slots()
        self.env['CAPACITY'] = '{"status":"available","running":0,"remaining":2,"next":["demo-1"],"granted":[]}'
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn('demo-1: no slot granted for new', error)
        self.assertIn('[docket] Slot granted', error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def grants(self, *rows, **capacity):
        self.env['CAPACITY'] = json.dumps({
            'running': 0, 'next': [], **capacity,
            'granted': [dict(ticket=ticket, job=job, expires=expires, id=identity)
                        for identity, (ticket, job, expires) in enumerate(rows, 42)],
        })

    def enforced_grant(self, job='new', *, tip=None, expires='2099-01-01T00:00:00Z'):
        self.slots()
        self.grants(('demo-1', job, expires))
        capacity = json.loads(self.env['CAPACITY'])
        pin = dict(id=42, tip=tip or self.git('rev-parse', 'HEAD'),
                   target=dict(repo='test/demo', branch='main'))
        capacity['granted'][0]['admission'] = pin
        self.env['CAPACITY'] = json.dumps(capacity)
        return pin

    def test_enforced_redeem_refusal_never_spawns(self):
        self.prepare()
        self.fill()
        self.enforced_grant()
        for reason in ('target changed since grant', 'overlap with PR #471: build.py'):
            with self.subTest(reason=reason):
                self.log.write_text('')
                self.env['REDEEM_ERROR'] = reason
                result = self.cli('start', 'demo-1', code=2)
                self.assertIn(reason, result)
                self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--json']])
                self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
                self.assertNotIn('- Launch:', self.loop.read_text())

    def test_plain_new_start_redeems_before_running_with_launch_label(self):
        self.prepare()
        self.fill()
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        redeem = ['docket', 'slot', 'redeem', 'demo-1', 'new', '42', '--json']
        self.assertIn(redeem, [c[:8] for c in self.calls])
        self.assertLess(self.calls.index(redeem), self.calls.index(run))
        self.assertIn('docket.launch=42', run)

    def test_plain_redeem_refusal_starts_nothing(self):
        self.prepare()
        self.fill()
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env['REDEEM_ERROR'] = 'grant already consumed'
        self.assertIn('grant already consumed', self.cli('start', 'demo-1', code=2))
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--json']])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_plain_redemption_with_wrong_reply_identity_reconciles_on_retry(self):
        self.prepare()
        self.fill()
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env.update(TRACK_REDEEM='1', REDEEM_REPLY=json.dumps(dict(
            state='launching', launch=dict(ticket='demo-1', job='new', id=43))))
        self.assertIn('unreadable docket redemption receipt for 42', self.cli('start', 'demo-1', code=2))
        self.assertIn('docket launch 42 is unresolved', self.cli('start', 'demo-1', code=2))
        self.assertIn(['hc', 'ls', '--all', '--label', 'docket.launch=42', '--label', 'ticket=demo-1', '--json'],
                      self.calls)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--json']])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_enforced_new_start_carries_redeemed_identity(self):
        self.prepare()
        self.fill()
        self.enforced_grant()
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('docket.launch=42', run)
        redeem = ['docket', 'slot', 'redeem', 'demo-1', 'new', '42', '--json']
        self.assertLess(self.calls.index(redeem), self.calls.index(run))

    def test_enforced_prepared_start_refuses_a_refreshed_tip_without_moving_head(self):
        self.prepare()
        self.fill()
        pin = self.enforced_grant()
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', 'commit', '-qm', 'advance', '--allow-empty')
        tip = self.git('rev-parse', 'HEAD')
        self.env['REFRESHED_TIP'] = tip
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn(tip, error)
        self.assertEqual(pin['tip'], self.git('rev-parse', 'HEAD', cwd=self.tree))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertIn(['launch-failed', 'demo-1', '42', '--json'], self.slot_calls())

    def advance_base(self, message='advance'):
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', 'commit', '-qm', message, '--allow-empty')
        return self.git('rev-parse', 'HEAD')

    def upstream_tip(self):
        self.git('switch', '-qc', 'checked-upstream')
        tip = self.advance_base()
        self.git('switch', '-q', 'main')
        return tip

    def test_enforced_go_creates_worktree_from_refreshed_tip(self):
        tip = self.upstream_tip()
        # Both the legacy checkout and the old grant still carry the old tip.
        self.enforced_grant()
        self.env.update(REFRESHED_TIP=tip, TRACK_REDEEM='1')
        self.assertEqual(self.go('--from', self.brief_source()).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--json']])
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), tip)
        self.assertIn(f'- Base: {tip}\n', self.brief.read_text())

    def test_repin_fast_forwards_an_unlaunched_build_then_start_redeems(self):
        self.prepare()
        self.fill()
        tip = self.advance_base()
        self.enforced_grant(tip=tip)
        self.cli('repin', 'demo-1')
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), tip)
        self.assertIn(f'- Base SHA: {tip}\n', self.loop.read_text())
        self.assertIn(f'- Base: {tip}\n', self.brief.read_text())
        self.assertEqual(self.slot_calls(), [])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_go_refuses_a_brief_changed_to_a_different_job_after_redemption(self):
        source = self.brief_source()
        self.enforced_grant('new')
        self.env.update(TRACK_REDEEM='1', EDIT_DESIGN_ON_REDEEM=str(source), MARKED='demo-1',
                        READY='[{"id":"demo-1","pickup":"needs_design","why":"missing"}]')
        result = self.go('--from', source, code=2)
        self.assertIn('redeemed for new, not design_round', result)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--json'],
                                             ['launch-failed', 'demo-1', '42', '--json']])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_checked_self_redeems_once_and_builds_at_returned_tip(self):
        tip = self.upstream_tip()
        self.enforced_grant()
        self.env.update(REFRESHED_TIP=tip, TRACK_REDEEM='1')
        self.assertEqual(self.go('--self', '--design', 'none'), str(self.tree))
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--self', '--json']])
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), tip)
        self.go('--self', '--design', 'none', code=2)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--self', '--json']])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_plain_self_refuses_wrong_running_identity(self):
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env['REDEEM_REPLY'] = json.dumps(dict(state='running', ticket='demo-1', job='self', id=43))
        self.assertIn('unreadable docket redemption receipt for 42', self.go('--self', '--design', 'none', code=2))
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--self', '--json']])
        self.assertFalse(self.tree.exists())

    def test_interrupted_checked_self_reconciles_the_running_redemption(self):
        self.enforced_grant()
        self.env.update(TRACK_REDEEM='1', KILL_AT='redeem')
        args = ('--self', '--design', 'none')
        self.go(*args, code=-9)
        self.env.pop('KILL_AT')
        self.assertIn('docket counts checked self launch 42 as running', self.go(*args, code=2))
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--self', '--json']])
        self.assertFalse(self.tree.exists())

    def test_enforced_design_round_redeems_its_own_job(self):
        self.prepare()
        self.fill('Design round: mockups only')
        self.enforced_grant('design_round')
        self.env.update(MARKED='demo-1', READY='[{"id":"demo-1","pickup":"needs_design","why":"missing"}]')
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'design_round', '42', '--json']])
        self.assertIn('docket.launch=42', next(c for c in self.calls if c[:2] == ['hc', 'run']))

    def test_enforced_after_pick_build_redeems_the_finishing_job(self):
        self.prepare()
        self.fill()
        with self.loop.open('a') as loop:
            loop.write('- Stage log: ' + json.dumps({'kind': 'stage', 'to': 'design'}) + '\n')
        self.enforced_grant('after_pick')
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'after_pick', '42', '--json']])
        self.assertIn('docket.launch=42', next(c for c in self.calls if c[:2] == ['hc', 'run']))

    def test_enforced_wrong_and_lapsed_grants_do_not_redeem(self):
        self.prepare()
        self.fill()
        for job, expires, reason in (('design_round', '2099-01-01T00:00:00Z', 'not new'),
                                      ('new', '2000-01-01T00:00:00Z', 'lapsed')):
            with self.subTest(job=job):
                self.enforced_grant(job, expires=expires)
                self.assertIn(reason, self.cli('start', 'demo-1', code=2))
                self.assertEqual(self.slot_calls(), [])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_repin_refuses_dirty_moved_diverged_and_launched_preparations(self):
        self.prepare()
        self.fill()
        tip = self.upstream_tip()
        self.enforced_grant(tip=tip)
        base = self.git('rev-parse', 'HEAD', cwd=self.tree)
        brief, loop = self.brief.read_bytes(), self.loop.read_bytes()
        dirty = self.tree/'uncommitted.txt'
        dirty.write_text('keep me')
        self.assertIn('clean worktree', self.cli('repin', 'demo-1', code=2))
        self.assertEqual(dirty.read_text(), 'keep me')
        dirty.unlink()
        self.git('merge', '--ff-only', tip, cwd=self.tree)
        self.assertIn('HEAD at the original Base SHA', self.cli('repin', 'demo-1', code=2))
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), tip)
        self.git('reset', '--keep', base, cwd=self.tree)
        diverged = self.advance_base('divergent change')
        self.enforced_grant(tip=diverged)
        # A recorded base that is on the divergent side must not be silently reset or merged.
        self.git('merge', '--ff-only', tip, cwd=self.tree)
        self.brief.write_bytes(brief.replace(base.encode(), tip.encode()))
        self.loop.write_bytes(loop.replace(base.encode(), tip.encode()))
        self.assertIn('not a fast-forward', self.cli('repin', 'demo-1', code=2))
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), tip)
        self.enforced_grant(tip=tip)
        self.cli('start', 'demo-1')
        self.assertIn('already attempted', self.cli('repin', 'demo-1', code=2))

    def test_enforced_concurrent_starts_launch_only_once(self):
        self.prepare()
        self.fill()
        self.enforced_grant()
        self.env['TRACK_REDEEM'] = '1'
        cmd = [sys.executable, SCRIPT, 'start', 'demo-1']
        attempts = [subprocess.Popen(cmd, env=self.env, cwd=self.repo, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True) for _ in range(2)]
        results = [child.communicate(timeout=10) for child in attempts]
        self.assertEqual(sorted(child.returncode for child in attempts), [0, 2], results)
        calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        self.assertEqual(sum(c[:3] == ['docket', 'slot', 'redeem'] for c in calls), 1)
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in calls), 1)

    def test_enforced_fallback_starts_the_saved_session_with_one_continuation(self):
        self.finished_pi_build_with_saved_error(CREDIT_ERROR)
        self.enforced_grant('resume', tip=self.upstream_tip())  # Preserve the existing branch at its old HEAD.
        self.env['DETAILS'] = self.env['DETAILS'].replace('"turn": 0', '"turn": 1')
        head = self.git('rev-parse', 'HEAD', cwd=self.tree)
        self.cli('fallback', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('docket.launch=42', run)
        self.assertEqual(run[-3:], ['--session', 'saved-pi-session',
                                    'Continue the interrupted build from where you stopped. Follow the same brief.'])
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), head)

    def test_interruption_after_redeem_with_no_terminal_keeps_same_launch_unresolved(self):
        self.prepare()
        self.fill()
        self.enforced_grant()
        self.env.update(TRACK_REDEEM='1', KILL_AT='redeem')
        self.cli('start', 'demo-1', code=-9)
        self.env.pop('KILL_AT')
        result = self.cli('start', 'demo-1', code=2)
        self.assertIn('docket launch 42 is unresolved (no matching Herdr evidence)', result)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--json']])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_interruption_after_plain_run_reconciles_even_after_docket_consumes_launching(self):
        self.prepare()
        self.fill()
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env.update(TRACK_REDEEM='1', KILL_AT='run')
        self.cli('start', 'demo-1', code=-9)
        receipt = json.loads((self.repo / '.git/dispatch-launch-demo-1.json').read_text())
        self.assertEqual(receipt['cwd'], str(self.tree))
        self.env.pop('KILL_AT')
        result = self.cli('start', 'demo-1', code=2)
        self.assertIn('docket launch 42 already started at t9', result)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--json']])
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def test_interrupted_live_fix_reconciles_before_any_label_or_send(self):
        self.live_build('idle')
        self.enforced_grant('fix_round')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.env.update(TRACK_REDEEM='1', KILL_AT='redeem')
        self.cli('round', 'demo-1', '--from', source, code=-9)
        self.env.pop('KILL_AT')
        result = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertIn('docket launch 42 is unresolved (no matching Herdr evidence)', result)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'fix_round', '42', '--json']])
        self.assertFalse(any(c[:2] in (['hc', 'label'], ['hc', 'send']) for c in self.calls))

    def test_interrupted_live_fix_labels_before_sending_and_never_resends(self):
        self.live_build('idle')
        self.enforced_grant('fix_round')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.env.update(TRACK_REDEEM='1', KILL_AT='send')
        self.cli('round', 'demo-1', '--from', source, code=-9)
        self.env.pop('KILL_AT')
        result = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertIn('docket launch 42 already started at t9', result)
        send, = [c for c in self.calls if c[:2] == ['hc', 'send']]
        label = ['hc', 'label', 't9', 'docket.launch=42']
        redeem = ['docket', 'slot', 'redeem', 'demo-1', 'fix_round', '42', '--json']
        self.assertLess(self.calls.index(redeem), self.calls.index(label))
        self.assertLess(self.calls.index(label), self.calls.index(send))

    def test_go_leaves_a_filled_build_for_start_on_the_grant(self):
        self.slots()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.grants(status='limit reached', remaining=0)
        error = self.go('--from', self.brief_source(), code=2)
        self.assertIn('no slot granted for new', error)
        self.assertIn('retry launch.py start demo-1', error)
        self.assertTrue(self.tree.is_dir())
        self.assertNotIn('<<FILL:', self.brief.read_text())
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'), status='limit reached', remaining=0)
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assert_no_github_credentials(run, 'pi')

    def test_granted_start_does_not_need_next_or_free_capacity(self):
        self.prepare()
        self.fill()
        self.slots()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00.123456789Z'), status='limit reached', remaining=0)
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_first_launch_claims_granted_and_slot_waiting_tickets_after_confirmation(self):
        self.prepare('--also', 'demo-2', 'demo-3')
        self.fill()
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='granted', status='open'),
                                        dict(id='demo-2', pickup='waiting_for_slot', status='open'),
                                        dict(id='demo-3', pickup='waiting_for_slot', status='in_progress')])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual([c for c in self.calls if c[:3] == ['hc', 'get', 't9'] or c[:2] == ['docket', 'update']], [
            ['hc', 'get', 't9', '--json'],  # pin the model, then send the brief
            ['hc', 'get', 't9', '--json'],
            ['docket', 'update', 'demo-1', '--status', 'in_progress'],
            ['docket', 'update', 'demo-2', '--status', 'in_progress'],
        ])

    def test_new_start_names_lapsed_and_mismatched_grants(self):
        self.prepare()
        self.fill()
        self.slots()
        for ticket, job, expires, reason in (
                ('demo-1', 'new', '2000-01-01T00:00:00Z', 'grant for new lapsed'),
                ('demo-1', 'design_round', '2099-01-01T00:00:00Z', 'granted to design_round, not new'),
                ('demo-2', 'new', '2099-01-01T00:00:00Z', 'no slot granted for new')):
            with self.subTest(ticket=ticket, job=job, expires=expires):
                self.grants((ticket, job, expires))
                error = self.cli('start', 'demo-1', code=2)
                self.assertIn(reason, error)
                self.assertIn('[docket] Slot granted', error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_granted_new_start_starts_when_next(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        self.assertIn('t9', self.cli('start', 'demo-1'))

    def test_granted_not_in_next_refused(self):
        self.prepare()
        self.fill()
        self.env.update(READY='[{"id":"demo-1","pickup":"granted"}]', CAPACITY='{"running":0,"next":[]}')
        self.assertIn('not unclaimed in docket ready --go', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def picked_live_design(self):
        self.live_build('idle')
        # Seed a live build waiting at the design gate, not a mockups-only brief.
        build = self.logged()[-1]
        self.assertEqual(build['to'], 'build')
        self.loop.write_text(self.loop.read_text().replace('- Stage log: ' + json.dumps(build),
                                                          '- Stage log: ' + json.dumps(dict(build, to='design'))))
        (self.root/'stages.json').write_text(json.dumps({'demo-1': 'design'}))
        self.assertEqual(self.stages()[-1], ('prepare', 'design', 'allowed'))
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.cli('design', 'demo-1', '--design', LINE)
        source = self.root/'findings.md'
        source.write_text('## This round\nBuild the picked design.')
        return source

    def test_resume_send_redeems_and_labels_before_delivering_file(self):
        self.live_build('idle')
        self.env['HC_TERMINAL_ID'] = 't75'  # the build's recorded coordinator
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        source = self.root / 'review follow-up.md'
        source.write_text('- Check the gate output.\n- Keep the existing brief.\n')
        self.assertEqual(self.cli('send', 'demo-1', '--from', source), 't9')
        self.assertEqual([c for c in self.calls if c[:3] == ['docket', 'slot', 'redeem']
                          or c[:2] in (['hc', 'label'], ['hc', 'send'], ['hc', 'run'])], [
            ['docket', 'slot', 'redeem', 'demo-1', 'resume', '42', '--json'],
            ['hc', 'label', 't9', 'docket.launch=42'],
            ['hc', 'send', 't9', '\n- Check the gate output.\n- Keep the existing brief.\n'],
        ])

    def test_resume_send_label_failure_returns_unused_launch(self):
        self.live_build('idle')
        self.env.update(HC_TERMINAL_ID='t75', LABEL_ERROR='1')
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        source = self.root / 'message.md'
        source.write_text('Please continue.')
        self.cli('send', 'demo-1', '--from', source, code=2)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'resume', '42', '--json'],
                                             ['launch-failed', 'demo-1', '42', '--json']])
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_resume_send_failure_keeps_uncertain_launch(self):
        self.live_build('idle')
        self.env.update(HC_TERMINAL_ID='t75', SEND_ERROR='1', TRACK_REDEEM='1')
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        source = self.root / 'message.md'
        source.write_text('Please continue.')
        self.cli('send', 'demo-1', '--from', source, code=2)
        self.assertIn('docket launch 42 is unresolved', self.cli('send', 'demo-1', '--from', source, code=2))
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'resume', '42', '--json']])
        self.assertEqual(sum(c[:2] == ['hc', 'send'] for c in self.calls), 1)

    def test_live_after_pick_round_sends_on_existing_grant(self):
        source = self.picked_live_design()
        self.slots()
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.env.update(READY='[{"id":"demo-1","pickup":"granted"}]',
                        STALLED='{"tickets":[{"id":"demo-1","accounted":{"kind":"waiting_for_slot"}}]}')

        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'after_pick', '42', '--json']])
        self.assertEqual([c for c in self.calls if c[:2] in (['hc', 'run'], ['hc', 'send'])],
                         [['hc', 'send', 't9', self.prompt(self.docs/'brief-r2.md')]])
        self.assertEqual(self.stages()[-1], ('design', 'build', 'allowed'))
        self.assertEqual(self.docket_stage(), 'build')
        self.assertEqual(self.events(), [])

    def test_live_after_pick_round_rejects_fix_round_grant(self):
        source = self.picked_live_design()
        self.enforced_grant('fix_round')
        before = self.loop.read_bytes()

        error = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertIn('granted to fix_round, not after_pick', error)
        self.assertEqual(self.slot_calls(), [])
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'run']) for c in self.calls))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertEqual(self.docket_stage(), 'design')

    def test_live_after_pick_round_asks_for_after_pick(self):
        source = self.picked_live_design()
        self.slots()
        self.env['GRANT_AFTER_ASK'] = json.dumps(dict(running=1, next=[], granted=[
            dict(ticket='demo-1', job='after_pick', expires='2099-01-01T00:00:00Z', id=42)]))
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'after_pick', '--json'],
                                             ['redeem', 'demo-1', 'after_pick', '42', '--json']])

    def test_live_after_pick_round_redeems_after_pick(self):
        source = self.picked_live_design()
        self.enforced_grant('after_pick')

        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'after_pick', '42', '--json']])
        self.assertEqual(self.stages()[-1], ('design', 'build', 'allowed'))

    def test_refused_live_after_pick_send_stays_in_design(self):
        source = self.picked_live_design()
        self.slots()
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.env['SEND_ERROR'] = '1'

        self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertEqual(self.stages()[-1], ('prepare', 'design', 'allowed'))
        self.assertEqual(self.docket_stage(), 'design')

    def test_round_asks_for_grant_then_sends(self):
        self.live_build('idle')
        self.slots()
        self.env['GRANT_AFTER_ASK'] = ('{"running":0,"granted":[{"ticket":"demo-1","job":"fix_round",'
                                       '"expires":"2099-01-01T00:00:00Z","id":42}]}')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'fix_round', '--json'],
                                             ['redeem', 'demo-1', 'fix_round', '42', '--json']])
        self.assertTrue(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_round_ask_reply_without_capacity_grant_sends_nothing(self):
        self.live_build('idle')
        self.slots()
        self.grants()
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        before = self.loop.read_bytes()
        error = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertIn('no slot granted for fix_round', error)
        self.assertIn('[docket] Slot granted', error)
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'run']) for c in self.calls))

    def test_round_cannot_use_another_jobs_grant(self):
        self.live_build('idle')
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        error = self.cli('round', 'demo-1', '--from', source, code=2)
        self.assertIn('granted to resume, not fix_round', error)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_round_waiting_for_slot_sends_nothing(self):
        self.live_build('idle')
        self.slots('{"state":"waiting"}')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        before = self.loop.read_bytes()
        self.assertIn('waiting for a slot; nothing sent', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'run']) for c in self.calls))
        self.assertFalse((self.docs/'brief-r2.md').exists())

    def test_round_refused_ask_stops_with_docket_message(self):
        self.live_build('idle')
        self.slots(code=2, err='demo-1: no build for this ticket')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.assertIn('no build for this ticket', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_granted_rerun_uses_grant_without_asking(self):
        self.live_build('idle')
        self.slots()
        self.grants(('demo-1', 'fix_round', '2099-01-01T00:00:00Z'))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'fix_round', '42', '--json']])
        self.assertEqual(self.stages()[-2:], [('build', 'review', 'allowed'), ('review', 'correct', 'allowed')])
        self.assertEqual(self.docket_stage(), 'correct')

    def test_prepared_round_requires_a_grant_for_start(self):
        self.park()
        self.cli('round', 'demo-1')
        self.slots('{"state":"waiting"}')
        source = self.root/'findings.md'
        text = (self.docs/'brief-r2.md').read_text()
        source.write_text(''.join(f'## {heading}\n{NONE if heading == "Design" else "Fix the gate."}\n'
                                  for heading in re.findall(r'<<FILL: (.*?)>>', text)))
        self.cli('fill', 'demo-1', '--from', source)
        self.log.write_text('')
        self.assertIn('waiting for a slot', self.cli('start', 'demo-1', code=2))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'fix_round', '--json']])
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'run']) for c in self.calls))

    def test_step_up_requires_step_up_grant(self):
        source = self.sol_round(1)
        self.slots()
        self.grants(('demo-1', 'fix_round', '2099-01-01T00:00:00Z'))
        self.assertIn('granted to fix_round, not step_up', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'keys']) for c in self.calls))
        self.grants(('demo-1', 'step_up', '2099-01-01T00:00:00Z'))
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertEqual(self.typed_texts(), ['/model openai-codex/gpt-6.3-astra'])

    def test_no_slot_verb_round_unchanged(self):
        self.live_build('idle')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [])

    def test_real_build_after_design_pick_asks_before_prepare(self):
        self.park()
        with self.loop.open('a') as loop:
            loop.write('- Stage log: ' + json.dumps({'kind': 'stage', 'to': 'design'}) + '\n')
        self.log.write_text('')
        self.slots('{"state":"waiting"}')
        source = self.root/'fills.md'
        source.write_text(f'## Design\n{NONE}\n')
        self.assertIn('waiting for a slot', self.go('--from', source, code=2))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'after_pick', '--json']])
        self.assertFalse(any(c[:2] in (['git', 'worktree'], ['hc', 'run']) for c in self.calls))

    def test_resume_asks_before_reopening(self):
        self.park()
        self.env['HC_TERMINAL_ID'] = 't75'  # the build's recorded coordinator
        self.log.write_text('')
        self.slots('{"state":"waiting"}')
        self.assertIn('waiting for a slot', self.cli('resume', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'resume', '--json']])

    def test_design_round_requires_design_grant(self):
        self.prepare()
        self.fill('Design round: mockups only')
        self.slots()
        self.env.update(MARKED='demo-1', READY='[{"id":"demo-1","pickup":"needs_design","why":"missing"}]')
        self.grants(status='available', remaining=1)
        self.assertIn('no slot granted for design_round', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        self.grants(('demo-1', 'design_round', '2099-01-01T00:00:00Z'), remaining=0)
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_prepared_real_build_after_pick_still_needs_after_pick_grant(self):
        self.prepare()
        self.fill()
        with self.loop.open('a') as loop:
            loop.write('- Stage log: ' + json.dumps({'kind': 'stage', 'to': 'design'}) + '\n')
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.assertIn('granted to new, not after_pick', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_self_handoff_must_release_the_running_slot_then_get_resume_grant(self):
        self.prepare('--self', '--design', 'none')
        self.cli('brief', 'demo-1', '--from', self.brief_source(), '--model', 'first/model')
        self.slots()
        self.grants(ids=['demo-1'])
        self.assertIn('docket slot release demo-1', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertEqual(self.slot_calls(), [])
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_self_build_refuses_to_take_finishing_jobs_grant(self):
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.assertIn('granted to resume, not new', self.go('--self', '--design', 'none', code=2))
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.slot_calls(), [])

    def test_prepare_self_also_requires_a_grant(self):
        self.slots()
        self.assertIn('no slot granted for new', self.prepare('--self', '--design', 'none', code=2))
        self.assertFalse(self.tree.exists())

    def test_self_build_takes_slot(self):
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.go('--self', '--design', 'none')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--self', '--json']])

    def test_self_build_releases_slot_on_failed_claim(self):
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env.update(TICKET_STATUSES='{"demo-1":"open"}', FAIL_CLAIM='demo-1')
        self.go('--self', '--design', 'none', code=2)
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'new', '42', '--self', '--json'],
                                             ['release', 'demo-1', '--json']])

    def test_self_build_release_probe_failure_does_not_mask_failed_claim(self):
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env.update(TICKET_STATUSES='{"demo-1":"open"}', FAIL_CLAIM='demo-1', FAIL_RELEASE_PROBE='1')
        error = self.go('--self', '--design', 'none', code=2)
        self.assertIn('slot release demo-1 skipped', error)
        self.assertIn("'update', 'demo-1', '--status', 'in_progress'", error)

    def test_granted_slot_starts_while_ready_says_waiting(self):
        # docket-nwi.11: capacity grants on read; ready --go can still say waiting_for_slot.
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.env['CAPACITY'] = '{"status":"limit reached","running":4,"remaining":0,"next":["demo-1"]}'
        self.assertIn('t9', self.cli('start', 'demo-1'))

    def test_waiting_without_grant_still_refused(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.env['CAPACITY'] = '{"status":"available","running":3,"remaining":1,"next":["demo-11"]}'
        self.assertIn('not unclaimed in docket ready --go', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_slot_help_failure_does_not_enable_legacy_admission(self):
        self.prepare()
        self.fill()
        self.env['SLOT_HELP_EXIT'] = '1'
        self.assertIn('cannot check docket slot support', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_legacy_capacity_uses_next(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = json.dumps({'status': 'no limit configured', 'running': 0,
                                           'remaining': None, 'next': ['demo-1']})
        self.assertIn('t9', self.cli('start', 'demo-1'))

    def test_no_capacity(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"running":1,"next":["demo-11"]}'
        self.refuse_start()

    def test_unreadable_herdr(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"running":null,"next":["demo-1"]}'
        self.refuse_start()

    def test_late_label(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env['LABEL'] = 'ticket=demo-2'
        self.refuse_start()

    def test_changed_target(self):
        self.prepare()
        self.fill()
        self.git('switch', '-q', '--detach', cwd=self.tree)
        self.refuse_start()

    def test_exited_never_relaunches(self):
        self.prepare()
        self.fill()
        self.env['GET'] = '{"state":"finished","turn":1,"status":{"state":"done"}}'
        self.cli('start', 'demo-1', code=1)
        self.assertIn('Terminal: t9', self.loop.read_text())
        self.assertIn('finished', self.loop.read_text())
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))
        self.cli('start', 'demo-1', code=2)
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def failed_start(self, prep=('--model', 'first/model'), design=NONE):
        self.prepare(*prep)
        self.fill(design)
        if design != NONE:
            self.slots()
            self.env.update(MARKED='demo-1', READY='[{"id":"demo-1","pickup":"granted"}]')
            self.grants(('demo-1', 'design_round', '2099-01-01T00:00:00Z'), remaining=0)
        self.env['GET'] = '{"state":"live","turn":0,"status":{"state":"idle"}}'
        self.cli('start', 'demo-1', code=1)
        self.assertIn('status=idle turn=0', self.loop.read_text())
        del self.env['GET']
        self.env.update(ADDRESS='t10', BRIEF_SUFFIX='-r2')
        self.log.write_text('')

    def test_restart_asks_for_resume_grant(self):
        self.failed_start()
        self.slots('{"state":"waiting"}')
        self.assertIn('waiting for a slot', self.cli('restart', 'demo-1', code=2))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'resume', '--json']])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        self.assertEqual(self.cli('restart', 'demo-1'), 't10')

    def test_restart_names_the_ask_for_a_mismatched_grant(self):
        self.failed_start()
        self.slots()
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        self.unchanged('restart', 'run docket slot ask demo-1 resume')
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_restart_after_idle_start(self):
        self.failed_start()
        self.unchanged('start', 'already attempted')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nRetry')
        self.assertIn('mismatched round paths', self.cli('round', 'demo-1', '--from', findings, code=2))
        before = self.loop.read_text()
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/session').touch()
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', 'second/model'])
        self.assertEqual(self.first_prompt(), self.prompt(self.brief))
        self.assertIn('?? .pi/session', self.brief.read_text())
        text = self.loop.read_text()
        self.assertTrue(text.startswith(before))
        self.assertIn('- Model: first/model', before)
        self.assertIn('- Terminal: t9', before)
        self.assertRegex(text, r'- Restart: \S+ previous terminal t9, reason terminal gone')
        self.assertIn('- Restart model: second/model', text)
        self.assertIn('- Restart terminal: t10', text)
        self.assertIn('status=working', text[len(before):])

    def test_restart_scoped_build(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.failed_start()
        self.env['CHECK_LOCK'] = '1'
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        labels = [run[i+1] for i, arg in enumerate(run) if arg == '--label']
        self.assertIn('ticket=demo-1', labels)
        self.assertIn('scope=demo-a', labels)
        self.assertEqual(run[run.index('--model') + 1], 'second/model')
        self.assertIn(['docket', 'stalled', '--scope', 'demo-a', '--json'], self.calls)
        self.assertIn('- Coordinator scope: demo-a', self.loop.read_text())
        self.assertIn('- Restart terminal: t10', self.loop.read_text())

    def test_restart_guards(self):
        self.prepare()
        self.fill()
        self.unchanged('restart', 'no launched terminal')
        self.cli('start', 'demo-1')
        self.log.write_text('')
        row = dict(address='t9', name='demo-1-build', state='live', cwd=str(self.tree))
        self.env.update(LIVE='idle', TERMINALS=json.dumps([row]))
        self.unchanged('restart', 'still live')
        del self.env['LIVE'], self.env['TERMINALS']
        report = self.docs/'report.md'
        report.touch()
        self.unchanged('restart', 'existing report')
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_restart_keeps_descendant_head_and_records_it(self):
        self.failed_start()
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        base = self.git('rev-parse', 'HEAD', cwd=self.tree)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'work', '--allow-empty', cwd=self.tree)
        head = self.git('rev-parse', 'HEAD', cwd=self.tree)
        self.assertEqual(self.cli('restart', 'demo-1'), 't10')
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), head)
        self.assertIn(f'- Base SHA: {base}\n', self.loop.read_text())
        self.assertIn(f'- Restart HEAD: {head}\n', self.loop.read_text())

    def test_restart_keeps_dirty_work_and_lists_it_in_the_brief(self):
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        self.log.write_text('')
        self.env.update(ADDRESS='t10', BRIEF_SUFFIX='-r2')
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'work', '--allow-empty', cwd=self.tree)
        staged = self.tree/'in progress.txt'
        staged.write_text('staged')
        self.git('add', 'in progress.txt', cwd=self.tree)
        staged.write_text('staged plus edits')
        untracked = self.tree/'new.txt'
        untracked.write_text('untracked')

        self.assertEqual(self.cli('restart', 'demo-1'), 't10')

        self.assertEqual(self.git('show', ':in progress.txt', cwd=self.tree), 'staged')
        self.assertEqual(staged.read_text(), 'staged plus edits')
        self.assertEqual(untracked.read_text(), 'untracked')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(self.first_prompt(), self.prompt(self.brief))
        self.assertIn('## Restart worktree', self.brief.read_text())
        self.assertIn('    AM "in progress.txt"\n    ?? new.txt', self.brief.read_text())

    def test_restart_refuses_diverged_head(self):
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'recorded base', '--allow-empty')
        self.failed_start()
        self.git('reset', '--soft', 'HEAD^', cwd=self.tree)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'diverged branch', '--allow-empty', cwd=self.tree)
        self.unchanged('restart', 'worktree HEAD does not descend from recorded base')
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_restart_finished_stale_claim(self):
        self.failed_start()
        self.env.update(TERMINALS='[{"address":"t9","state":"finished","name":"demo-1-build"}]',
                        READY=json.dumps([CLAIM]), CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}')
        self.assertEqual(self.cli('restart', 'demo-1'), 't10')
        self.assertNotIn('Restart model:', self.loop.read_text())

    def test_restart_after_two_failed_attempts(self):
        self.failed_start()
        t9 = dict(address='t9', name='demo-1-build', state='finished', cwd=str(self.tree))
        t10 = dict(address='t10', name='demo-1-build', state='finished', cwd=str(self.tree))
        self.env.update(GET='{"state":"live","turn":0,"status":{"state":"idle"}}',
                        TERMINALS=json.dumps([t9]))
        pending = self.tree/'old <<FILL: status>>'
        pending.touch()
        self.cli('restart', 'demo-1', code=1)
        self.assertIn(pending.name, self.brief.read_text())
        pending.unlink()
        del self.env['GET']
        self.env.update(
            ADDRESS='t11',
            TERMINALS=json.dumps([t9, t10]),
            DETAILS=json.dumps({
                't9': dict(t9, labels={'ticket': 'demo-1'}),
                't10': dict(t10, labels={'ticket': 'demo-1'}),
                't11': dict(state='live', status=dict(state='working'), turn=0),
            }),
        )
        self.assertEqual(self.cli('restart', 'demo-1'), 't11')
        self.assertNotIn('## Restart worktree', self.brief.read_text())
        self.assertIn('- Restart terminal: t11', self.loop.read_text())

    def test_restart_refuses_unrelated_same_name_terminal(self):
        self.failed_start()
        t9 = dict(address='t9', name='demo-1-build', state='finished', cwd=str(self.tree))
        other_tree = str(self.root / 'other-build')
        cases = [
            ('different cwd', dict(address='t1', name='demo-1-build', state='finished', cwd=other_tree),
             dict(ticket='demo-1')),
            ('different ticket', dict(address='t1', name='demo-1-build', state='finished', cwd=str(self.tree)),
             dict(ticket='demo-2')),
            ('live same build', dict(address='t1', name='demo-1-build', state='live', cwd=str(self.tree)),
             dict(ticket='demo-1')),
            ('live different cwd', dict(address='t1', name='demo-1-build', state='live', cwd=other_tree),
             dict(ticket='demo-2')),
            ('scratch session', dict(address='t1', name='demo-1-build', state='finished', cwd=str(self.tree)),
             dict(ticket='demo-1', scratch='1')),
            ('issue chat', dict(address='t1', name='demo-1-build', state='finished', cwd=str(self.tree)),
             dict(ticket='demo-1', role='issue-chat')),
        ]
        for label, row, labels in cases:
            with self.subTest(label):
                self.env.update(
                    TERMINALS=json.dumps([row, t9]),
                    DETAILS=json.dumps({'t1': dict(row, labels=labels), 't9': dict(t9, labels={'ticket': 'demo-1'})}),
                )
                self.unchanged('restart', 'name in use: demo-1-build')

    def test_idle_does_not_confirm(self):
        self.prepare()
        self.fill()
        self.env['GET'] = '{"state":"live","turn":0,"status":{"state":"idle"}}'
        self.cli('start', 'demo-1', code=1)
        self.assertTrue(any(c[:3] == ['hc', 'wait', 't9'] for c in self.calls))
        self.assertIn('idle', self.loop.read_text())

    def test_turn_confirms_without_status(self):
        self.prepare('--model', 'claude:claude-haiku-5-5')  # The brief is in the start command.
        self.fill()
        self.env['GET'] = '{"state":"live","turn":1,"status":null}'
        self.cli('start', 'demo-1')
        self.assertIn('turn=1', self.loop.read_text())

    def test_failed_claim_preserves_launch_and_sibling_hold(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env.update(FAIL_CLAIM='demo-1', READY=json.dumps([
            dict(id='demo-1', pickup='unclaimed'), dict(id='demo-2', pickup='unclaimed')]))
        error = self.cli('start', 'demo-1', code=1)
        self.assertIn('claim demo-1 by hand', error)
        self.assertIn('do not relaunch', error)
        self.assertIn('Terminal: t9', self.loop.read_text())
        self.assertIn('claim demo-1 by hand', self.loop.read_text())
        self.assertIn('Held: demo-2', self.loop.read_text())
        self.assertIn(['docket', 'update', 'demo-2', '--status', 'in_progress'], self.calls)
        self.assertIn('already attempted', self.cli('start', 'demo-1', code=2))
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def test_failed_hold_is_not_a_launch_refusal(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env['HOLD_ERROR'] = '2'
        self.assertIn('demo-2', self.cli('start', 'demo-1', code=1))
        self.assertIn('Terminal: t9', self.loop.read_text())

    def test_missing_address_is_not_confirmation(self):
        self.prepare()
        self.fill()
        self.env['ADDRESS'] = ''
        self.cli('start', 'demo-1', code=1)
        self.assertFalse(any(c[:2] == ['hc', 'get'] and c[2] != 't75' for c in self.calls))

    def test_uncached_remote_default(self):
        self.git('remote', 'add', 'origin', 'https://github.com/example/example.git')
        self.assertIn('default', self.prepare(branch='trunk', code=2))
        self.assertFalse(self.tree.exists())

    def test_malformed_capacity(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"running":"unknown","next":["demo-1"]}'
        self.refuse_start()

    def test_also_cannot_expand_to_extra_tickets(self):
        self.assertIn('invalid ticket', self.prepare('--also', 'demo-2 demo-3', code=2))
        self.assertFalse(self.tree.exists())

    def test_no_loop_field_injection(self):
        self.prepare('--model', 'provider/model\n- Tickets: demo-1 demo-9', code=2)
        self.assertFalse(self.tree.exists())

    def test_explicit_new_path(self):
        target = self.root / 'another folder'
        self.prepare('--worktree', target)
        self.assertEqual(self.git('branch', '--show-current', cwd=target), 'feat/demo-1-launch')
        self.assertIn('- Worktree: ~/another folder\n', self.loop.read_text())

    def test_explicit_worktree_outside_home_keeps_its_absolute_path(self):
        home = self.root / 'home'
        home.mkdir()
        self.env['HOME'] = str(home)
        target = self.root / 'another folder'
        self.prepare('--worktree', target)
        self.assertEqual(self.git('branch', '--show-current', cwd=target), 'feat/demo-1-launch')
        self.assertIn(f'- Worktree: {target}\n', self.loop.read_text())
        self.assertIn(f'- Worktree: {target} on feat/demo-1-launch\n', self.brief.read_text())

    def test_shared_loop_cannot_append_to_another_file(self):
        self.prepare()
        self.fill()
        original = self.loop.read_bytes()
        os.link(self.loop, self.repo / 'unrelated')
        self.refuse_start()
        self.assertEqual((self.repo / 'unrelated').read_bytes(), original)

    def test_work_branch(self):
        remote = self.root/'origin.git'
        self.git('init', '-q', '--bare', '-b', 'main', remote)
        self.git('remote', 'add', 'origin', remote)
        self.git('push', '-q', 'origin', 'main')
        self.git('switch', '-qc', 'work')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'integration', '--allow-empty')
        self.git('push', '-q', 'origin', 'work')
        self.git('switch', '-q', 'main')
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'
        self.assertIn('work branch', self.prepare(branch='work', code=2))
        self.assertIn('default', self.prepare(branch='main', code=2))
        self.prepare()
        target = self.git('rev-parse', 'origin/work')
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), target)
        self.assertIn(f'- Base SHA: {target}', self.loop.read_text())

    def test_default_branch(self):
        self.assertIn('default', self.prepare(branch='main', code=2))

    def test_linked_default_is_not_an_unrelated_head(self):
        code = self.root/'code'
        self.git('clone', '-q', self.repo, code)
        self.git('switch', '-qc', 'other', cwd=code)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'unrelated', '--allow-empty', cwd=code)
        self.env['BRANCHES'] = json.dumps(dict(code_repo=str(code), work_branch='main', default_branch='main'))
        self.tree = self.root / 'code-worktrees' / 'demo-1-build'
        self.prepare()
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), self.git('rev-parse', 'main', cwd=code))
        self.fill()
        self.env['BRANCHES'] = json.dumps(dict(code_repo=str(self.repo), work_branch='main', default_branch='main'))
        self.assertIn('code_repo', self.cli('start', 'demo-1', code=2))

    def test_linked_code_repo(self):
        code = self.root/'src'/'code'
        self.git('clone', '-q', self.repo, code)
        self.git('update-ref', 'refs/remotes/origin/work', 'HEAD', cwd=code)
        self.env.update(OTHER=str(code), BRANCHES=json.dumps(dict(
            code_repo=str(code), work_branch='work', default_branch='main')))
        self.tree = code.parent/'code-worktrees'/'demo-1-build'
        self.assertEqual(self.prepare(), str(self.brief))
        self.assertIn('- Worktree: ~/src/code-worktrees/demo-1-build\n', self.loop.read_text())
        self.assertIn('- Main checkout (ticket repo): ~/ticket repo\n', self.brief.read_text())
        self.assertFalse(self.git('branch', '--list', 'feat/*'))
        self.assertEqual(self.git('rev-parse', 'feat/demo-1-launch', cwd=code),
                         self.git('rev-parse', 'origin/work', cwd=code))
        self.fill()
        self.cli('start', 'demo-1')

    def test_other_repo_work_branch(self):
        other = self.root/'other'
        self.git('clone', '-q', self.repo, other)
        self.git('worktree', 'add', '-qb', 'integration', self.tree, cwd=other)
        self.env['BRANCHES'] = '{"work_branch":"main","default_branch":"main"}'
        self.env['OTHER'] = str(other)
        self.assertIn('work branch', self.prepare('--worktree', self.tree, branch='integration', code=2))

    def test_other_repo_default(self):
        self.git('symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/trunk')
        self.git('worktree', 'add', '-qb', 'trunk', self.tree)
        self.assertIn('default', self.prepare('--worktree', self.tree, branch='trunk', code=2))

    def test_detached(self):
        self.git('worktree', 'add', '-q', '--detach', self.tree)
        self.assertIn('detached', self.prepare('--worktree', self.tree, code=2))

    def test_wrong_branch(self):
        self.git('worktree', 'add', '-qb', 'other', self.tree)
        self.assertIn('branch', self.prepare('--worktree', self.tree, code=2))

    def test_name_in_use(self):
        self.env['NAME'] = 'demo-1-build'
        self.assertIn('name', self.prepare(code=2))
        self.assertFalse(self.tree.exists())

    def test_live_label(self):
        self.env['LABEL'] = 'ticket=demo-1'
        self.assertIn('demo-1', self.prepare(code=2))
        self.assertFalse(self.tree.exists())

    def test_existing_brief(self):
        self.docs.mkdir(parents=True)
        self.brief.write_text('keep')
        self.prepare(code=2)
        self.assertFalse(self.loop.exists())
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.brief.read_text(), 'keep')

    def test_not_main_checkout(self):
        self.git('worktree', 'add', '-qb', 'other', self.tree)
        self.assertIn('main checkout', self.prepare(cwd=self.tree, code=2))

    def test_launch_keeps_tracked_build_records_free_of_the_home_prefix(self):
        self.prepare()
        # The checker looks at tracked records, including locally rewritten ones.
        self.git('add', self.brief, self.loop)
        text = self.brief.read_text()
        self.assertIn('- Worktree: ~/ticket repo-worktrees/demo-1-build on feat/demo-1-launch\n', text)
        self.assertIn('- Main checkout (ticket repo): ~/ticket repo\n', text)
        self.assertIn('- Report: ~/ticket repo/builds/demo-1/report.md\n', text)
        cd = re.search(r'\((cd .+?) && python3 ', text)[1]
        self.assertEqual(subprocess.check_output(['sh', '-ec', cd + ' && pwd'],
                                                 cwd=self.tree, env=self.env, text=True).strip(), str(self.repo))
        self.fill()
        self.cli('start', 'demo-1')
        loop = self.loop.read_text()
        self.assertNotIn(str(self.root), self.brief.read_text())
        self.assertNotIn(str(self.root), loop)
        self.assertIn('- Worktree: ~/ticket repo-worktrees/demo-1-build\n', loop)
        self.assertIn('- Brief: ~/ticket repo/builds/demo-1/brief.md\n', loop)
        self.assertIn('- Report: ~/ticket repo/builds/demo-1/report.md\n', loop)
        # A minimal house checkout lets the real gate run without upstream clones.
        source = SCRIPT.parents[3]
        (self.repo / 'scripts').mkdir()
        for name in ('check.py', 'check_factory.py', 'house_toml.py'):
            shutil.copy(source / 'scripts' / name, self.repo / 'scripts')
        shutil.copytree(self.factory, self.repo / 'factory')
        shutil.copytree(source / '.factory', self.repo / '.factory')
        (self.repo / 'skills').mkdir()
        (self.repo / 'catalog.toml').write_text('')
        (self.repo / 'README.md').write_text('# Scratch skills\n')
        check = subprocess.run([sys.executable, 'scripts/check.py'], cwd=self.repo, env=self.env,
                               capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_prepare(self):
        self.assertEqual(self.prepare(), str(self.brief))
        self.assertEqual(self.git('branch', '--show-current', cwd=self.tree), 'feat/demo-1-launch')
        text = self.brief.read_text()
        self.assertIn('## Design\n<<FILL: Design>>\n\n## Done when', text)
        self.assertIn('beyond the Design section, stop', self.worker_body())
        self.assertNotIn('beyond the Design section, stop', text)
        done = text.split('## Done when')[1].split('## Report back')[0]
        self.assertIn("cd ~/'ticket repo'", done)
        self.assertIn('closeout.py gate demo-1 --gate', done)
        for rule in ('hc kill', 'guard refuses', 'docket hold', '--tools read --no-mcp --no-skills'):
            self.assertIn(rule, self.worker_body())
            self.assertNotIn(rule, text)
        for item in ('- Coordinator: Herdr terminal t75\n', '<<FILL: Goal>>', '- Test-session model: anthropic/claude-haiku-5-5\n',
                     '~/ticket repo', '~/ticket repo-worktrees/demo-1-build', '~/ticket repo/builds/demo-1/report.md', self.git('rev-parse', 'HEAD')):
            self.assertIn(item, text)
        self.assertNotIn('{model}', text)
        for item in ('anthropic/claude-haiku-5-5', 'demo-1-build', 'feat/demo-1-launch', '~/ticket repo/builds/demo-1/brief.md',
                     'Fix rounds: 0', self.git('rev-parse', 'HEAD')):
            self.assertIn(item, self.loop.read_text())

    def test_prepare_reads_the_repo_factory_file(self):
        own = self.repo / '.factory/imports/house.yaml'
        own.parent.mkdir(parents=True)
        good = (SCRIPT.parents[3] / '.factory/imports/house.yaml').read_text().replace('name: skills', 'name: demo')
        own.write_text(good.replace('stage: build', 'stage: deploy', 1))
        error = self.prepare(code=2)
        self.assertIn(f'repo factory file {own} is invalid', error)
        self.assertIn("stage 'deploy' is not a shared factory stage", error)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.loop.exists())

        own.write_text(good)
        self.assertEqual(self.prepare(), str(self.brief))

    def test_brief_pins_model_on_test_sessions(self):
        self.prepare('--model', 'first/model')
        first = self.brief.read_text()
        self.assertIn('- Test-session model: first/model\n', first)
        self.assertNotIn('{model}', first)
        self.assertIn('- Model: first/model\n', self.loop.read_text())

        self.fill()
        self.cli('start', 'demo-1')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'parked', '--allow-empty', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        row = dict(address='t9', name='demo-1-build', state='live', cwd=str(self.tree))
        self.env.update(ADDRESS='t9', HC_TERMINAL_ID='t76', LIVE='idle', TERMINALS=json.dumps([row]),
                        READY='[{"id":"demo-1","pickup":"turn_ended"}]',
                        STALLED='{"tickets":[{"id":"demo-1","accounted":{"kind":"turn_ended","terminal":"t9"}}]}',
                        CAPACITY='{"running":1,"next":[],"remaining":0,"status":"limit reached"}')
        self.loop.write_text(self.loop.read_text() + '- Restart model: second/model\n')
        second = Path(self.cli('round', 'demo-1')).read_text()
        self.assertIn('- Test-session model: second/model\n', second)
        self.assertNotIn('--model first/model', second)
        self.assertNotIn('{model}', second)

    def test_agy_launch_records_harness_and_falls_back_to_pi_on_neon_limit(self):
        self.env['MODELS'] = 'provider model context\ngoogle-ai-ultra gemini-4-neon 128K\nopenai-codex gpt-6.2-sol 128K'
        self.set_builder('agy', 'gemini-4-neon-medium')
        self.assertIn('Default: agy:gemini-4-neon-medium', self.cli('model', 'show'))
        self.log.write_text('')

        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.assertEqual(self.go('--from', source).splitlines()[-1], 't9')
        loop_text = self.loop.read_text()
        self.assertIn('- Harness: agy\n', loop_text)
        self.assertIn('- Model: gemini-4-neon-medium\n', loop_text)
        # Per-worktree .agents/hooks.json is written with matcher "*" and excluded without hiding other .agents/ files.
        hooks_file = self.tree / '.agents' / 'hooks.json'
        hook_cfg = json.loads(hooks_file.read_text())
        expected_hook = str((SCRIPT.resolve().parents[3] / 'pi' / 'house-guard' / 'agy-hook.py').resolve())
        self.assertEqual(hook_cfg['house-guard']['PreToolUse'], [{
            'matcher': '*',
            'hooks': [{'type': 'command', 'command': expected_hook, 'timeout': 30}],
        }])
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')
        exclude_path = Path(self.git('rev-parse', '--git-path', 'info/exclude', cwd=self.tree))
        if not exclude_path.is_absolute():
            exclude_path = self.tree / exclude_path
        self.assertIn('/.agents/hooks.json', exclude_path.read_text().splitlines())
        self.assertNotIn('.agents/', exclude_path.read_text().splitlines())
        # Brief's read-only pi test session keeps a valid Pi model, not the agy model id.
        self.assertIn('- Test-session model: google-ai-ultra/gemini-4-neon\n', self.brief.read_text())
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assert_no_github_credentials(run, 'agy')
        agy_args = run[run.index('agy') + 1:]
        self.assertEqual(agy_args[:2], ['--settings', json.dumps({'trustedWorkspaces': [str(self.tree)]}, separators=(',', ':'))])
        self.assertEqual(agy_args[2:], ['--model', 'gemini-4-neon-medium', '--dangerously-skip-permissions',
                                        '-i', self.prompt(self.brief)])
        self.assertNotIn('-p', agy_args)
        self.assertNotIn('--print', agy_args)

        # model show lists live agy builds with agy: prefix.
        details = {'t9': dict(state='live', labels=dict(ticket='demo-1'), argv=run[run.index('env'):])}
        self.env['DETAILS'] = json.dumps(details)
        self.env['TERMINALS'] = json.dumps([dict(address='t9', state='live')])
        self.assertIn('demo-1 t9 agy:gemini-4-neon-medium', self.cli('model', 'show'))
        del self.env['DETAILS']
        del self.env['TERMINALS']

        # Neon limit in running agy build marks agy:gemini-4-neon-medium limited without sending to agy.
        self.log.write_text('')
        self.env.update(
            GET=json.dumps(dict(state='live', status=dict(app='antigravity', state='error'), turn=2,
                                labels=dict(ticket='demo-1'), cwd=str(self.tree), name='demo-1-build')),
            SCREEN='Error: 429 usage limit reached\n──────────\n> Auto mode\n──────────\n? for shortcuts   auto · Gemini 4 Neon · medium',
        )
        err = self.cli('fallback', 'demo-1', code=2)
        self.assertIn('marked agy:gemini-4-neon-medium limited', err)
        self.assertIn('openai-codex/gpt-6.2-sol', err)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertIn('agy:gemini-4-neon-medium', json.loads((self.root/'state/dispatch/limited.json').read_text()))

        # Next new launch falls back to Pi with the first listed unlimited model.
        self.log.write_text('')
        self.env.update(ADDRESS='t10', GET='{"state":"live","status":{"state":"working"},"turn":1}',
                        READY='[{"id":"demo-2","pickup":"unclaimed"}]', CAPACITY='{"running":0,"next":["demo-2"]}')
        self.cli('go', 'demo-2', '--name', 'demo-2-next-pi', '--branch', 'feat/next-pi', '--from', source)
        next_loop = (self.repo/'builds/demo-2/loop.md').read_text()
        self.assertIn('- Harness: pi\n', next_loop)
        self.assertIn('- Model: openai-codex/gpt-6.2-sol\n', next_loop)
        pi_run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('pi', pi_run)
        self.assertNotIn('agy', pi_run)

        # Resetting the limit restores agy for subsequent launches.
        self.cli('reset-limit', 'agy:gemini-4-neon-medium')
        self.cli('prepare', 'demo-3', '--name', 'demo-3-back-agy', '--branch', 'feat/back-agy')
        third_loop = (self.repo/'builds/demo-3/loop.md').read_text()
        self.assertIn('- Harness: agy\n', third_loop)
        self.assertIn('- Model: gemini-4-neon-medium\n', third_loop)

    def test_agy_launch_refuses_unsafe_or_tracked_worktree_hooks(self):
        # Tracked .agents/hooks.json refuses launch rather than dirtying a tracked file.
        self.prepare('--model', 'agy:gemini-4-neon-medium')
        self.fill()
        agents = self.tree / '.agents'
        agents.mkdir()
        hooks_file = agents / 'hooks.json'
        hooks_file.symlink_to(self.root / 'elsewhere.json')
        err = self.cli('start', 'demo-1', code=2)
        self.assertIn('refusing unguarded agy launch', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

        hooks_file.unlink()
        hooks_file.write_text('{}\n')
        self.git('add', '.agents/hooks.json', cwd=self.tree)
        err = self.cli('start', 'demo-1', code=2)
        self.assertIn('tracked in git', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

        self.git('rm', '-q', '--cached', '.agents/hooks.json', cwd=self.tree)
        hooks_file.unlink()
        self.cli('start', 'demo-1')
        self.assertTrue(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertTrue(hooks_file.is_file())
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')

        # Restart into agy also refuses if .agents/hooks.json becomes a symlink.
        hooks_file.unlink()
        hooks_file.symlink_to(self.root / 'elsewhere.json')
        self.log.write_text('')
        err = self.cli('restart', 'demo-1', '--model', 'agy:gemini-4-neon-low', code=2)
        self.assertIn('refusing unguarded agy launch', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_agy_round_sends_to_done_build(self):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.go('--model', 'agy:gemini-4-neon-medium', '--from', source)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'parked', '--allow-empty', cwd=self.tree)
        (self.tree / '.agents' / 'hooks.json').unlink()
        (self.docs/'report.md').write_text('first report')
        row = dict(address='t9', name='demo-1-build', state='live', cwd=str(self.tree))
        findings = self.root/'findings.md'
        findings.write_text('## This round\nFix the guard.\n')
        self.log.write_text('')
        self.env.update(
            LIVE='done',
            TERMINALS=json.dumps([row]),
            GET=json.dumps(dict(state='live', status=dict(app='antigravity', state='done'), turn=3)),
            READY='[{"id":"demo-1","pickup":"turn_ended"}]',
            STALLED='{"tickets":[{"id":"demo-1","accounted":{"kind":"turn_ended","terminal":"t9"}}]}',
            CAPACITY='{"running":1,"next":[],"remaining":0,"status":"limit reached"}',
            SCREEN=(
                'All done.\n'
                '──────────\n'
                '> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)\n'
                '──────────\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
            ),
        )
        self.cli('round', 'demo-1', '--from', findings)
        sends = [c for c in self.calls if c[:2] == ['hc', 'send']]
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0][2], 't9')
        self.assertIn(str(self.docs/'brief-r2.md'), sends[0][3])
        self.assertFalse(any(c[:2] == ['hc', 'keys'] for c in self.calls))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertTrue((self.tree / '.agents' / 'hooks.json').is_file())
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')
        self.assertIn('- Fix rounds: 1\n', self.loop.read_text())
        self.assertIn('- Report: ~/ticket repo/builds/demo-1/report-r2.md', self.loop.read_text())

    def test_agy_round_closes_quota_menu_with_escape_before_send(self):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.go('--model', 'agy:gemini-4-neon-medium', '--from', source)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'parked', '--allow-empty', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        row = dict(address='t9', name='demo-1-build', state='live', cwd=str(self.tree))
        findings = self.root/'findings.md'
        findings.write_text('## This round\nFix the guard.\n')
        self.log.write_text('')
        self.env.update(
            LIVE='done',
            TERMINALS=json.dumps([row]),
            GET=json.dumps(dict(state='live', status=dict(app='antigravity', state='done'), turn=3)),
            READY='[{"id":"demo-1","pickup":"turn_ended"}]',
            STALLED='{"tickets":[{"id":"demo-1","accounted":{"kind":"turn_ended","terminal":"t9"}}]}',
            CAPACITY='{"running":1,"next":[],"remaining":0,"status":"limit reached"}',
            DISPATCH_AGY_ESC_WAIT='0',
            SCREEN=(
                'Individual quota reached. Resets in 4 hours.\n'
                '> Upgrade\n'
                '  Buy top-up credits\n'
                '  Switch model\n'
                '  Not now\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
            ),
            AFTER_ESC=(
                '──────────\n'
                '> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)\n'
                '──────────\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
            ),
        )
        self.cli('round', 'demo-1', '--from', findings)
        hc_calls = [c for c in self.calls if c[0] == 'hc' and c[1] in ('read', 'keys', 'send')]
        self.assertIn(['hc', 'keys', 't9', 'esc'], hc_calls)
        esc_idx = hc_calls.index(['hc', 'keys', 't9', 'esc'])
        send_indices = [i for i, c in enumerate(hc_calls) if c[:2] == ['hc', 'send']]
        self.assertEqual(len(send_indices), 1)
        send_idx = send_indices[0]
        self.assertLess(esc_idx, send_idx)
        self.assertIn(['hc', 'read', '--lines', '0', 't9'], hc_calls[:esc_idx])
        self.assertIn(['hc', 'read', '--lines', '0', 't9'], hc_calls[esc_idx + 1:send_idx])
        self.assertIn(str(self.docs/'brief-r2.md'), hc_calls[send_idx][3])

    def test_agy_round_refuses_when_quota_menu_stays_open_or_editor_not_empty(self):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.go('--model', 'agy:gemini-4-neon-medium', '--from', source)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'parked', '--allow-empty', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        row = dict(address='t9', name='demo-1-build', state='live', cwd=str(self.tree))
        findings = self.root/'findings.md'
        findings.write_text('## This round\nFix the guard.\n')
        quota_screen = (
            'Individual quota reached. Resets in 4 hours.\n'
            '> Upgrade\n'
            '  Buy top-up credits\n'
            '  Switch model\n'
            '  Not now\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        self.env.update(
            LIVE='done',
            TERMINALS=json.dumps([row]),
            GET=json.dumps(dict(state='live', status=dict(app='antigravity', state='done'), turn=3)),
            READY='[{"id":"demo-1","pickup":"turn_ended"}]',
            STALLED='{"tickets":[{"id":"demo-1","accounted":{"kind":"turn_ended","terminal":"t9"}}]}',
            CAPACITY='{"running":1,"next":[],"remaining":0,"status":"limit reached"}',
            DISPATCH_AGY_ESC_WAIT='0',
            SCREEN=quota_screen,
        )
        # Menu stays open after Escape -> refuses without sending.
        self.log.write_text('')
        err = self.cli('round', 'demo-1', '--from', findings, code=2)
        self.assertIn('agy quota menu still open', err)
        self.assertIn(['hc', 'keys', 't9', 'esc'], self.calls)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

        # Menu closes after Escape, but editor is not empty -> refuses without sending.
        self.log.write_text('')
        self.env['AFTER_ESC'] = (
            '──────────\n'
            '> /upgrade\n'
            '──────────\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        err = self.cli('start', 'demo-1', code=2)
        self.assertIn('cannot verify empty agy editor', err)
        self.assertIn(['hc', 'keys', 't9', 'esc'], self.calls)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

        # No menu, but editor has draft text -> refuses without Escape or send.
        (self.repo / 'screen').unlink(missing_ok=True)
        self.env.pop('AFTER_ESC', None)
        self.env['SCREEN'] = (
            '──────────\n'
            '> partial draft\n'
            '──────────\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        self.log.write_text('')
        err = self.cli('start', 'demo-1', code=2)
        self.assertIn('cannot verify empty agy editor', err)
        self.assertFalse(any(c[:2] in (['hc', 'keys'], ['hc', 'send']) for c in self.calls))

    def test_agy_fallback_recognizes_quota_menu_in_blocked_state(self):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.go('--model', 'agy:gemini-4-neon-medium', '--from', source)
        self.log.write_text('')
        self.env.update(
            MODELS='openai-codex gpt-6.3-astra\nanthropic claude-opus-5-5',
            GET=json.dumps(dict(state='live', status=dict(app='antigravity', state='blocked'), turn=2,
                                labels=dict(ticket='demo-1'), cwd=str(self.tree), name='demo-1-build')),
            SCREEN=(
                'Individual quota reached. Resets in 4 hours.\n'
                '> Upgrade\n'
                '  Buy top-up credits\n'
                '  Switch model\n'
                '  Not now\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
            ),
        )
        err = self.cli('fallback', 'demo-1', code=2)
        self.assertIn('marked agy:gemini-4-neon-medium limited', err)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        self.assertIn('agy:gemini-4-neon-medium', marks)
        self.assertIsNotNone(marks['agy:gemini-4-neon-medium']['until'])

    def agy_limited_build(self, status, screen):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.go('--model', 'agy:gemini-4-neon-medium', '--from', source)
        self.log.write_text('')
        self.env.update(
            MODELS='openai-codex gpt-6.3-astra\nanthropic claude-opus-5-5',
            GET=json.dumps(dict(state='live', status=dict(app='antigravity', **status), turn=2,
                                labels=dict(ticket='demo-1'), cwd=str(self.tree), name='demo-1-build')),
            SCREEN=screen)

    def agy_mark(self):
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        return marks['agy:gemini-4-neon-medium']

    def test_agy_fallback_marks_native_error_message_with_reset(self):
        native = ('Individual quota reached. Please upgrade your subscription to increase your limits. '
                  'Resets in 1h54m0s.')
        self.agy_limited_build(dict(state='error', msg=native),
                               'working on it\n──────────\n> \n──────────\n'
                               '? for shortcuts                                  auto · Gemini 4 Neon · medium\n')
        before = datetime.now(timezone.utc)
        err = self.cli('fallback', 'demo-1', code=2)
        self.assertIn('marked agy:gemini-4-neon-medium limited', err)
        until = datetime.fromisoformat(self.agy_mark()['until'])
        self.assertLess(abs((until - before) - timedelta(hours=1, minutes=54)), timedelta(minutes=1))
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_agy_fallback_marks_new_screen_with_clock_reset(self):
        self.agy_limited_build(dict(state='blocked'), (
            "\u26a0 You've reached your Google AI Ultra quota limit. Resets 3:32 PM.\n"
            '> Upgrade your plan\n'
            '  Add AI credits\n'
            '  Switch model\n'
            '  Not now\n'
            '  Wait until quota resets 3:32 PM\n'
            '  Keyboard: \u2191/\u2193 navigate, enter select, esc dismiss\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'))
        err = self.cli('fallback', 'demo-1', code=2)
        self.assertIn('marked agy:gemini-4-neon-medium limited', err)
        until = datetime.fromisoformat(self.agy_mark()['until']).astimezone()
        self.assertEqual((until.hour, until.minute), (15, 32))
        now = datetime.now().astimezone()
        self.assertGreater(until, now)
        self.assertLessEqual(until - now, timedelta(days=1, hours=1))

    def test_agy_fallback_marks_real_captured_screen(self):
        self.env['AGY_MODELS'] = ('gemini-4-neon-medium  Gemini 4 Neon (Medium)\n'
                                  'gemini-4-carbon-medium  Gemini 4 Carbon (Medium)')
        self.agy_limited_build(dict(state='blocked'), REAL_AGY_QUOTA_SCREEN)
        self.cli('fallback', 'demo-1', code=2)
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        until = datetime.fromisoformat(marks['agy:gemini-4-carbon-medium']['until']).astimezone()
        self.assertEqual((until.hour, until.minute), (15, 32))
        self.assertGreater(until, datetime.now().astimezone())

    def test_agy_fallback_ignores_quoted_new_screen_wording(self):
        self.agy_limited_build(dict(state='blocked'), (
            'For example:\n'
            "\u26a0 You've reached your Google AI Ultra quota limit. Resets 3:32 PM.\n"
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'))
        self.cli('fallback', 'demo-1', code=2)
        self.assertFalse((self.root/'state/dispatch/limited.json').exists())

    def codex_run(self):
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        return run[run.index('codex'):]

    def test_restart_in_codex_starts_guarded_codex_in_the_worktree(self):
        self.failed_start()
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'codex:gpt-6-luna'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo-1-build', self.run_labels(run))
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        codex = self.codex_run()
        hook = str(SCRIPT.parents[3]/'pi/house-guard/codex-hook.py')
        self.assertEqual(codex[:2], ['codex', '-c'])
        self.assertIn(f'hooks.PreToolUse=[{{matcher="^(Bash|apply_patch)$",hooks=[{{type="command",command="{hook}",timeout=30}}]}}]', codex)
        self.assertIn('hooks.state={"/<session-flags>/config.toml:pre_tool_use:0:0"={trusted_hash="sha256:fake-house-hook"}}', codex)
        self.assertIn(f'projects={{"{self.tree}"={{trust_level="trusted"}}}}', codex)
        self.assertEqual(codex[codex.index('--model'):], [
            '--model', 'gpt-6-luna', '--sandbox', 'workspace-write', '--ask-for-approval', 'never',
            '--cd', str(self.tree), '--add-dir', str(self.repo/'.git'), '--add-dir', str(self.repo/'builds'),
            self.codex_prompt()])
        self.assertNotIn('--dangerously-bypass-approvals-and-sandbox', codex)
        self.assertNotIn('--dangerously-bypass-hook-trust', codex)
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')
        self.assertFalse((self.tree/'.codex').exists())
        loop_text = self.loop.read_text()
        self.assertIn('- Restart harness: codex\n', loop_text)
        self.assertIn('- Restart model: gpt-6-luna\n', loop_text)

    def codex_prompt(self):
        return self.codex_run()[-1]

    def test_restart_in_codex_refuses_when_codex_does_not_trust_the_hook(self):
        self.failed_start()
        self.env['CODEX_NO_HOOKS'] = '1'
        err = self.cli('restart', 'demo-1', '--model', 'codex:gpt-6-luna', code=2)
        self.assertIn('refusing unguarded codex launch: codex lists 0 house hooks, expected 1', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

        del self.env['CODEX_NO_HOOKS']
        self.env['CODEX_UNTRUSTED'] = '1'
        err = self.cli('restart', 'demo-1', '--model', 'codex:gpt-6-luna', code=2)
        self.assertIn('refusing unguarded codex launch: codex did not trust the house hook (modified)', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_codex_worker_launch_uses_guard_and_configured_effort(self):
        worker = self.factory/'workers/writer/worker.md'
        worker.write_text(worker.read_text().replace('type: pi', 'type: codex').replace(
            'model: anthropic/claude-haiku-5-5', 'model: gpt-6-luna'))
        receipt = json.loads(self.cli('worker', 'writer', 'sk-x'))
        self.assertEqual(receipt['harness'], 'codex')
        codex = self.codex_run()
        self.assertIn('-c', codex)
        self.assertIn('model_reasoning_effort="medium"', codex)
        self.assertFalse(any(arg.startswith('projects=') for arg in codex), 'main checkout must get no trust override')
        self.assertEqual(codex[codex.index('--model'):codex.index('--model') + 2], ['--model', 'gpt-6-luna'])
        self.assertIn('--add-dir', codex)
        self.assertFalse((self.repo/'.codex').exists())

    def test_resume_codex_build_finds_its_session_and_resumes_it(self):
        sid = '01a28f51-ea52-7342-a5db-5bc600bbb7cc'
        self.prepare('--model', 'codex:gpt-6-luna')
        self.fill()
        self.cli('start', 'demo-1')
        self.env['CODEX_HOME'] = str(self.root/'codex-home')
        day = self.root/'codex-home/sessions/2026/12/23'
        day.mkdir(parents=True)
        (day/f'rollout-2026-12-23T12-20-43-{sid}.jsonl').write_text(json.dumps(dict(
            type='session_meta', payload=dict(id=sid, cwd=str(self.tree)))) + '\n')
        row = dict(address='t9', name='demo-1-build', state='finished', cwd=str(self.tree))
        self.env.update(ADDRESS='t10', TERMINALS=json.dumps([row]),
                        GET='{"state":"live","status":{"app":"codex","state":"idle"},"turn":0}')
        self.log.write_text('')
        self.assertEqual(self.cli('resume', 'demo-1'), 't10')
        codex = self.codex_run()
        self.assertEqual(codex[codex.index('--model'):codex.index('--model') + 2], ['--model', 'gpt-6-luna'])
        self.assertEqual(codex[codex.index('resume'):codex.index('resume') + 2], ['resume', sid])
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')

    def restart_limited(self, recorded='first/model', models=''):
        self.failed_start()
        self.set_builder('pi', 'google-ai-ultra/gemini-4-neon')
        self.env['MODELS'] = f'first model 128K\nsecond model 128K\n{models}'
        state = self.root/'state/dispatch'
        state.mkdir(parents=True, exist_ok=True)
        (state/'limited.json').write_text(json.dumps({recorded: dict(reason='x', until=None)}))
        return state

    def restart_model(self, *args):
        self.assertEqual(self.cli('restart', 'demo-1', *args), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        return run[run.index('--model') + 1]

    def test_restart_skips_limited_recorded_model_for_host_default(self):
        self.restart_limited('first/model', 'google-ai-ultra gemini-4-neon 128K')
        self.assertEqual(self.restart_model(), 'google-ai-ultra/gemini-4-neon')
        text = self.loop.read_text()
        self.assertIn('- Restart model: google-ai-ultra/gemini-4-neon', text)

    def test_restart_names_the_model_it_chose(self):
        self.restart_limited('first/model', 'google-ai-ultra gemini-4-neon 128K')
        result = subprocess.run([sys.executable, SCRIPT, 'restart', 'demo-1'], env=self.env, cwd=self.repo,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.stdout.strip(), 't10', result.stderr)
        self.assertIn('first/model is limited', result.stderr)
        self.assertIn('google-ai-ultra/gemini-4-neon', result.stderr)

    def test_restart_uses_first_unlimited_fallback_when_default_limited(self):
        state = self.restart_limited('first/model', 'google-ai-ultra gemini-4-neon 128K\nsecond model 128K')
        (state/'limited.json').write_text(json.dumps({
            'first/model': dict(reason='x', until=None), 'google-ai-ultra/gemini-4-neon': dict(reason='x', until=None)}))
        self.set_fallback('google-ai-ultra/gemini-4-neon', 'second/model')
        self.assertEqual(self.restart_model(), 'second/model')
        self.assertIn('- Restart model: second/model', self.loop.read_text())

    def test_restart_keeps_unlimited_recorded_model(self):
        self.failed_start()
        self.assertEqual(self.cli('restart', 'demo-1'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--model') + 1], 'first/model')
        self.assertNotIn('Restart model:', self.loop.read_text())

    def test_restart_explicit_model_wins_over_limit(self):
        self.restart_limited()
        self.assertEqual(self.restart_model('--model', 'second/model'), 'second/model')

    def test_agy_provider_check_refuses_unknown_model(self):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        err = self.go('--model', 'agy:nonexistent-model', '--from', source, code=2)
        self.assertIn('agy lists no model nonexistent-model', err)
        self.assertFalse(self.tree.exists() or self.loop.exists())

    def test_pi_fallback_skips_agy_entries_for_in_session_switch(self):
        self.limited_build()
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        self.set_fallback('agy:gemini-4-neon-medium', 'anthropic/claude-opus-5-5')
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.typed_texts(), ['/model anthropic/claude-opus-5-5', '/bifrost pin'])
        self.assertFalse(any(c[3].startswith('/') for c in self.calls if c[:2] == ['hc', 'send']))

    def run_labels(self, run):
        return [run[i + 1] for i, arg in enumerate(run) if arg == '--label']

    def test_start_sets_herdr_space_label(self):
        self.prepare('--model', 'provider/test')
        self.fill()
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo-1-build', self.run_labels(run))
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))

        self.log.write_text('')
        self.env.update(ADDRESS='t10', READY='[{"id":"demo-2","pickup":"unclaimed"}]',
                        CAPACITY='{"running":0,"next":["demo-2"]}')
        self.cli('prepare', 'demo-2', '--name', 'demo-2-agy-build', '--branch', 'feat/demo-2-agy',
                 '--model', 'agy:gemini-4-neon-medium')
        agy_brief = self.repo / 'builds/demo-2/brief.md'
        text = agy_brief.read_text().replace('<<FILL: Design>>', NONE)
        agy_brief.write_text(re.sub('<<FILL: .*?>>', 'done', text))
        self.assertEqual(self.cli('start', 'demo-2'), 't10')
        agy_run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo-2-agy-build', self.run_labels(agy_run))
        self.assertEqual(agy_run[agy_run.index('--cwd') + 1], str(self.tree.parent / 'demo-2-agy-build'))

    def test_restart_preserves_a_legacy_build_name(self):
        self.failed_start()
        self.loop.write_text(self.loop.read_text().replace('- Build name: demo-1-build\n',
                                                           '- Build name: demo-build\n'))
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--name') + 1], 'demo-build')
        self.assertIn('herdr.space=demo-build', self.run_labels(run))
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))

    def test_restart_uses_recorded_legacy_sibling(self):
        self.tree = self.root / 'demo-build'
        self.failed_start(('--model', 'first/model', '--worktree', self.tree))
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertIn('herdr.space=demo-1-build', run)

    def test_restart_sets_herdr_space_label_for_agy(self):
        self.failed_start()
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'agy:gemini-4-neon-medium'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo-1-build', self.run_labels(run))
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertIn('agy', run)
        self.assertTrue((self.tree / '.agents' / 'hooks.json').is_file())
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')
        loop_text = self.loop.read_text()
        self.assertIn('- Restart harness: agy\n', loop_text)
        self.assertIn('- Restart model: gemini-4-neon-medium\n', loop_text)

    def test_restart_in_claude_code_uses_auto_mode_and_a_named_session(self):
        self.failed_start()
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'claude:claude-haiku-5-5'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo-1-build', self.run_labels(run))
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        claude = run[run.index('claude'):]
        self.assertEqual(claude[:5], ['claude', '--model', 'claude-haiku-5-5', '--permission-mode', 'auto'])
        self.assertNotIn('--dangerously-skip-permissions', claude)
        self.assertNotIn('bypassPermissions', claude)
        self.assertEqual(claude[5:8], ['--autocompact', '150000', '--session-id'])
        self.assertRegex(claude[8], r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')
        config = json.loads((Path(self.env['HOME']) / '.claude.json').read_text())
        self.assertEqual(config['projects'][str(self.tree.resolve())], {'hasTrustDialogAccepted': True})
        loop_text = self.loop.read_text()
        self.assertIn('- Restart harness: claude\n', loop_text)
        self.assertIn('- Restart model: claude-haiku-5-5\n', loop_text)

    def test_round_launch_sets_herdr_space_label(self):
        self.park()
        self.log.write_text('')
        findings = self.root / 'findings.md'
        findings.write_text('## This round\nFix the gate.\n')
        self.assertEqual(self.cli('round', 'demo-1', '--from', findings).splitlines()[-1], 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo-1-build', self.run_labels(run))
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))

    def test_round_launch_sets_herdr_space_label_for_agy(self):
        self.park('--model', 'agy:gemini-4-neon-medium')
        (self.tree / '.agents' / 'hooks.json').unlink()
        self.log.write_text('')
        findings = self.root / 'findings.md'
        findings.write_text('## This round\nFix the agy round.\n')
        self.assertEqual(self.cli('round', 'demo-1', '--from', findings).splitlines()[-1], 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo-1-build', self.run_labels(run))
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertIn('agy', run)
        self.assertTrue((self.tree / '.agents' / 'hooks.json').is_file())
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')

    def finished_pi_build(self):
        self.prepare('--model', 'openai-codex/gpt-6.3-astra')
        self.fill()
        self.cli('start', 'demo-1')
        first, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        first_gh_dir = self.assert_no_github_credentials(first, 'pi')
        (first_gh_dir / 'hosts.yml').write_text('old build state')
        row = dict(address='t9', name='demo-1-build', state='finished', cwd=str(self.tree))
        self.env.update(
            ADDRESS='t10',
            TERMINALS=json.dumps([row]),
            READ_SCREEN='Done.\nTo resume this session: pi --session 01a2858e-de5f-752d-b318-336532e0b06a\n',
            GET='{"state":"live","status":{"app":"pi","state":"idle"},"turn":0}',
        )
        self.log.write_text('')
        return first_gh_dir

    def test_resume_skips_limited_model_without_changing_harness(self):
        first_gh_dir = self.finished_pi_build()
        self.env['MODELS'] = GPT_LISTING
        self.set_fallback('agy:gemini-4-neon-medium', 'openai-codex/gpt-6.2-sol')
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({
            'openai-codex/gpt-6.3-astra': dict(reason='usage limit', until=None),
        }))
        self.cli('resume', 'demo-1')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('pi'):],
                         ['pi', '--model', 'openai-codex/gpt-6.2-sol', '--session',
                          '01a2858e-de5f-752d-b318-336532e0b06a'])
        self.assertNotEqual(self.assert_no_github_credentials(run, 'pi'), first_gh_dir)
        self.assertIn('- Fallback model: openai-codex/gpt-6.2-sol\n', self.loop.read_text())
        self.assertEqual(self.events(), [('fallback', 'build'), ('recovery', 'build')])

    def test_resume_pi_build_from_finished_screen(self):
        first_gh_dir = self.finished_pi_build()
        self.slots()
        self.grants(('demo-1', 'fix_round', '2099-01-01T00:00:00Z'))
        self.assertIn('granted to fix_round, not resume', self.cli('resume', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        out = self.cli('resume', 'demo-1')
        self.assertEqual(out, 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('ticket=demo-1', run)
        self.assertIn('herdr.space=demo-1-build', run)
        self.assertIn('--outlive-parent', run)
        self.assertNotEqual(self.assert_no_github_credentials(run, 'pi'), first_gh_dir)
        self.assertEqual(run[run.index('pi'):],
                         ['pi', '--model', 'openai-codex/gpt-6.3-astra', '--session',
                          '01a2858e-de5f-752d-b318-336532e0b06a'])
        loop = self.loop.read_text()
        self.assertIn('- Previous terminal: t9\n- Terminal: t10\n', loop)
        self.assertEqual(sum(1 for line in loop.splitlines() if line.startswith('- Terminal: ')), 1)

    def test_resume_uses_recorded_legacy_sibling(self):
        self.tree = self.root / 'demo-build'
        self.prepare('--model', 'openai-codex/gpt-6.3-astra', '--worktree', self.tree)
        self.fill()
        self.cli('start', 'demo-1')
        self.env.update(ADDRESS='t10', READ_SCREEN='pi --session legacy-session',
                        GET='{"state":"live","status":{"app":"pi","state":"idle"},"turn":0}')
        self.log.write_text('')
        self.assertEqual(self.cli('resume', 'demo-1'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertIn('legacy-session', run)

    def test_resume_skips_limited_model_and_logs_fallback(self):
        old = 'anthropic/claude-opus-5-5'
        target = 'openai-codex/gpt-6.2-sol'
        self.set_fallback(old, 'anthropic/claude-sonnet-5-5', target, 'anthropic/claude-haiku-5-5')
        self.env['MODELS'] = GPT_LISTING
        self.prepare('--model', old)
        self.fill()
        self.cli('start', 'demo-1')
        state = self.root/'state'/'dispatch'
        state.mkdir(parents=True)
        (state/'limited.json').write_text(json.dumps({model: {'until': None} for model in
                                                     (old, 'anthropic/claude-sonnet-5-5')}))
        self.env.update(ADDRESS='t10', READ_SCREEN='To resume this session: pi --session saved-pi-session',
                        GET='{"state":"live","status":{"app":"pi","state":"idle"},"turn":0}')
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.log.write_text('')
        self.assertEqual(self.cli('resume', 'demo-1'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('pi'):], ['pi', '--model', target, '--session', 'saved-pi-session'])
        self.assert_no_github_credentials(run, 'pi')
        loop = self.loop.read_text()
        self.assertEqual(loop.count(f'- Fallback model: {target}\n'), 1)
        self.assertEqual(loop.count(f'- Fallback: t9 {old} -> {target}: recorded model is limited\n'), 1)
        self.assertEqual(self.events(), [('fallback', 'build'), ('recovery', 'build')])

    def test_resume_agy_build_installs_guard_and_resumes_conversation(self):
        self.prepare('--model', 'agy:gemini-4-neon-medium')
        self.fill()
        self.cli('start', 'demo-1')
        hooks_file = self.tree / '.agents' / 'hooks.json'
        hooks_file.unlink()
        row = dict(address='t9', name='demo-1-build', state='finished', cwd=str(self.tree))
        self.env.update(
            ADDRESS='t10',
            TERMINALS=json.dumps([row]),
            READ_SCREEN='Resume with -c (or command below):\nagy --conversation=852f696c-8cff-482b-8b6a-ea9593fb46b4\n',
            GET='{"state":"live","status":{"app":"antigravity","state":"idle"},"turn":0}',
        )
        self.log.write_text('')
        out = self.cli('resume', 'demo-1')
        self.assertEqual(out, 't10')
        self.assertTrue(hooks_file.is_file())
        self.assertEqual(self.git('status', '--porcelain', cwd=self.tree), '')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('ticket=demo-1', run)
        self.assertIn('herdr.space=demo-1-build', run)
        self.assert_no_github_credentials(run, 'agy')
        agy_args = run[run.index('agy'):]
        self.assertEqual(agy_args, [
            'agy', '--settings', json.dumps({'trustedWorkspaces': [str(self.tree)]}, separators=(',', ':')),
            '--model', 'gemini-4-neon-medium',
            '--conversation', '852f696c-8cff-482b-8b6a-ea9593fb46b4',
            '--dangerously-skip-permissions',
        ])
        loop = self.loop.read_text()
        self.assertIn('- Previous terminal: t9\n- Terminal: t10\n', loop)

    def test_resume_falls_back_to_session_store_when_terminal_gone(self):
        import sqlite3
        self.prepare('--model', 'agy:gemini-4-neon-medium')
        self.fill()
        self.cli('start', 'demo-1')
        db_dir = self.root / '.gemini' / 'antigravity-cli'
        db_dir.mkdir(parents=True)
        conn = sqlite3.connect(db_dir / 'conversation_summaries.db')
        conn.execute(
            'CREATE TABLE conversation_summaries ('
            'conversation_id TEXT, workspace_uris TEXT, last_modified_time TEXT, parent_conversation_id TEXT)'
        )
        conn.execute(
            'INSERT INTO conversation_summaries VALUES (?, ?, ?, ?)',
            ('subagent-id-1234', json.dumps([self.tree.as_uri()]), '2026-12-18 05:00:00+00:00', 'parent-1'),
        )
        conn.execute(
            'INSERT INTO conversation_summaries VALUES (?, ?, ?, ?)',
            ('11111111-2222-3333-4444-555555555555', json.dumps([self.tree.as_uri()]), '2026-12-18 04:50:00+00:00', ''),
        )
        conn.commit()
        conn.close()
        self.env.update(
            ADDRESS='t10',
            TERMINALS='[]',
            GET='{"state":"live","status":{"app":"antigravity","state":"idle"},"turn":0}',
        )
        self.log.write_text('')
        self.assertEqual(self.cli('resume', 'demo-1'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('11111111-2222-3333-4444-555555555555', run)

    def test_resume_falls_back_to_pi_session_dir_when_terminal_gone(self):
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        encoded = '--' + str(self.tree).lstrip('/').replace('/', '-') + '--'
        sdir = self.root / '.pi' / 'agent' / 'sessions' / encoded
        sdir.mkdir(parents=True)
        (sdir / '2026-12-18T01-00-00Z_aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee.jsonl').write_text(
            json.dumps({'type': 'session', 'id': 'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee', 'cwd': str(self.tree)}) + '\n'
        )
        self.env.update(
            ADDRESS='t10',
            TERMINALS='[]',
            GET='{"state":"live","status":{"app":"pi","state":"idle"},"turn":0}',
        )
        self.log.write_text('')
        self.assertEqual(self.cli('resume', 'demo-1'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee', run)

    def test_resume_refuses_when_live_missing_session_or_stopped(self):
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        before = self.loop.read_text()

        # Still live
        live_row = dict(address='t9', name='demo-1-build', state='live', cwd=str(self.tree))
        self.env.update(TERMINALS=json.dumps([live_row]), LIVE='idle')
        self.log.write_text('')
        err = self.cli('resume', 'demo-1', code=2)
        self.assertIn('still live', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertEqual(self.loop.read_text(), before)

        # Finished, no session id anywhere
        self.env.pop('LIVE', None)
        finished_row = dict(address='t9', name='demo-1-build', state='finished', cwd=str(self.tree))
        self.env.update(TERMINALS=json.dumps([finished_row]))
        self.log.write_text('')
        err = self.cli('resume', 'demo-1', code=2)
        self.assertIn('session id', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertEqual(self.loop.read_text(), before)

        # Held by stop instruction
        self.env.update(
            READ_SCREEN='To resume this session: pi --session 01a2858e-de5f-752d-b318-336532e0b06a\n',
            NOTES='- 2026-01-01 user: [instruction abc stop round 1 terminal t9] stop\n',
        )
        self.log.write_text('')
        err = self.cli('resume', 'demo-1', code=2)
        self.assertIn('stop abc', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertEqual(self.loop.read_text(), before)

    def test_hold_limit_records_mark_and_docket_hold(self):
        out = self.cli('hold-limit', 'demo-1', 'pi:google-ai-ultra/gemini-4-neon',
                       '--reason', 'Wait for Pi reset', '--until', '2099-01-01T12:00:00Z')
        self.assertEqual(out, 'demo-1: held on limit:google-ai-ultra/gemini-4-neon')
        self.assertIn(
            ['docket', 'hold', 'demo-1', '--reason', 'limit:google-ai-ultra/gemini-4-neon Wait for Pi reset'],
            self.calls,
        )
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        self.assertEqual(marks['google-ai-ultra/gemini-4-neon']['until'], '2099-01-01T12:00:00+00:00')
        self.assertEqual(marks['google-ai-ultra/gemini-4-neon']['reason'], 'Wait for Pi reset')

        # Existing mark is preserved when --until is omitted.
        self.log.write_text('')
        self.cli('hold-limit', 'demo-2', 'google-ai-ultra/gemini-4-neon')
        self.assertIn(
            ['docket', 'hold', 'demo-2', '--reason', 'limit:google-ai-ultra/gemini-4-neon'],
            self.calls,
        )
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        self.assertEqual(marks['google-ai-ultra/gemini-4-neon']['until'], '2099-01-01T12:00:00+00:00')
        self.assertEqual(marks['google-ai-ultra/gemini-4-neon']['reason'], 'Wait for Pi reset')

        # Works for agy models too (without --until -> until is None).
        self.log.write_text('')
        self.cli('hold-limit', 'demo-1', 'agy:gemini-4-neon-medium', '--reason', 'Agy quota')
        self.assertIn(
            ['docket', 'hold', 'demo-1', '--reason', 'limit:agy:gemini-4-neon-medium Agy quota'],
            self.calls,
        )
        marks = json.loads((self.root/'state/dispatch/limited.json').read_text())
        self.assertIsNone(marks['agy:gemini-4-neon-medium']['until'])

    def test_hold_limit_validation_scope_and_failure(self):
        err = self.cli('hold-limit', 'demo-1', 'not-a-model', code=2)
        self.assertIn('expected provider/model or agy:model', err)
        self.assertFalse(any(c[:2] == ['docket', 'hold'] for c in self.calls))

        err = self.cli('hold-limit', 'demo-1', 'google-ai-ultra/gemini-4-neon',
                       '--until', '2000-01-01T00:00:00Z', code=2)
        self.assertIn('in the past', err)
        self.assertFalse(any(c[:2] == ['docket', 'hold'] for c in self.calls))

        err = self.cli('hold-limit', 'demo-1', 'google-ai-ultra/gemini-4-neon',
                       '--reason', 'line1\nline2', code=2)
        self.assertIn('multiline', err)
        self.assertFalse(any(c[:2] == ['docket', 'hold'] for c in self.calls))

        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        err = self.cli('hold-limit', 'demo-2', 'google-ai-ultra/gemini-4-neon', code=2)
        self.assertIn('outside coordinator scope', err)
        self.assertFalse(any(c[:2] == ['docket', 'hold'] for c in self.calls))
        self.env.pop('OWN')

        self.env['HOLD_ERROR'] = '2'
        self.cli('hold-limit', 'demo-1', 'google-ai-ultra/gemini-4-neon', code=2)
        self.assertFalse((self.root/'state/dispatch/limited.json').exists())

    def test_startup_first_turn_usage_limit_marks_model_without_retrying(self):
        house = 'anthropic/claude-haiku-5-5'
        self.env['MODELS'] = (
            'provider model context\n'
            f'{house.replace("/", " ", 1)} 128K\n'
            'openai-codex gpt-6.3-astra 128K\n'
            'anthropic claude-opus-5-5 128K\n'
        )
        template = (SCRIPT.parents[1] / 'brief-template.md').read_text()
        source = self.root / 'fills.md'
        source.write_text(''.join(
            f'## {name}\n{NONE if name == "Design" else name}\n'
            for name in re.findall(r'<<FILL: (.*?)>>', template)
        ))

        # 1. Native error status on first turn (even with turn=1) marks model and exits 1 without retry.
        self.env['GET'] = json.dumps({
            'state': 'live',
            'turn': 1,
            'status': {
                'app': 'pi',
                'state': 'error',
                'msg': "429 You've reached your monthly Google AI Ultra allowance in third-party apps.",
            },
        })
        err = self.cli('go', 'demo-1', '--name', 'demo-1-b-limit', '--branch', 'feat/limit', '--from', source, code=1)
        self.assertIn(house, err)
        self.assertIn('429', err)
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))
        marks = json.loads((self.root / 'state' / 'dispatch' / 'limited.json').read_text())
        self.assertIn(house, marks)
        self.assertIn('monthly Google AI Ultra allowance', marks[house]['reason'])
        self.assertIn('- Usage limit:', (self.repo / 'builds/demo-1/loop.md').read_text())

        # Next launch skips the newly marked model.
        self.log.write_text('')
        self.env.update(
            ADDRESS='t10',
            GET='{"state":"live","status":{"state":"working"},"turn":1}',
            READY='[{"id":"demo-2","pickup":"unclaimed"}]',
            CAPACITY='{"running":0,"next":["demo-2"]}',
        )
        self.cli('go', 'demo-2', '--name', 'demo-2-b-next', '--branch', 'feat/next', '--from', source)
        run = [c for c in self.calls if c[:2] == ['hc', 'run']][-1]
        self.assertEqual(run[run.index('--model') + 1], 'anthropic/claude-opus-5-5')  # Anthropic entries come before GPT.

    def test_startup_screen_refusal_and_non_limit_error(self):
        template = (SCRIPT.parents[1] / 'brief-template.md').read_text()
        source = self.root / 'fills.md'
        source.write_text(''.join(
            f'## {name}\n{NONE if name == "Design" else name}\n'
            for name in re.findall(r'<<FILL: (.*?)>>', template)
        ))

        # 1. Agy quota menu in blocked state on first turn marks agy model with reset timestamp.
        self.env.update(
            ADDRESS='t9',
            GET=json.dumps({'state': 'live', 'turn': 1, 'status': {'app': 'antigravity', 'state': 'blocked'}}),
            SCREEN=(
                'Individual quota reached. Resets in 4 hours.\n'
                '> Upgrade\n'
                '  Buy top-up credits\n'
                '  Switch model\n'
                '  Not now\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
            ),
        )
        err = self.cli(
            'go', 'demo-1', '--name', 'demo-1-b-agy', '--branch', 'feat/agy',
            '--model', 'agy:gemini-4-neon-medium', '--from', source, code=1,
        )
        self.assertIn('agy:gemini-4-neon-medium', err)
        self.assertIn('Individual quota reached', err)
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)
        marks = json.loads((self.root / 'state' / 'dispatch' / 'limited.json').read_text())
        self.assertIn('agy:gemini-4-neon-medium', marks)
        self.assertIsNotNone(marks['agy:gemini-4-neon-medium']['until'])

        # 2. Pi screen refusal without native msg on first turn marks Pi model.
        (self.root / 'state' / 'dispatch' / 'limited.json').unlink()
        self.log.write_text('')
        self.env.update(
            ADDRESS='t9',
            READY='[{"id":"demo-2","pickup":"unclaimed"}]',
            CAPACITY='{"running":0,"next":["demo-2"]}',
            GET=json.dumps({'state': 'live', 'turn': 0, 'status': {'app': 'pi', 'state': 'error'}}),
            SCREEN='Error: 429 Too Many Requests\nCurrent model: openai-codex/gpt-6.3-astra\n',
        )
        err = self.cli(
            'go', 'demo-2', '--name', 'demo-2-b-pi-screen', '--branch', 'feat/pi-screen',
            '--model', 'openai-codex/gpt-6.3-astra', '--from', source, code=1,
        )
        self.assertIn('openai-codex/gpt-6.3-astra', err)
        marks = json.loads((self.root / 'state' / 'dispatch' / 'limited.json').read_text())
        self.assertIn('openai-codex/gpt-6.3-astra', marks)

        # 3. Non-limit error on startup does NOT mark limited.json.
        (self.root / 'state' / 'dispatch' / 'limited.json').unlink()
        self.log.write_text('')
        self.env.update(
            ADDRESS='t9',
            READY='[{"id":"demo-3","pickup":"unclaimed"}]',
            CAPACITY='{"running":0,"next":["demo-3"]}',
            GET=json.dumps({'state': 'live', 'turn': 0, 'status': {'app': 'pi', 'state': 'error', 'msg': '401 unauthorized'}}),
            SCREEN='Error: 401 unauthorized\nCurrent model: openai-codex/gpt-6.3-astra\n',
        )
        self.cli(
            'go', 'demo-3', '--name', 'demo-3-b-auth', '--branch', 'feat/auth',
            '--model', 'openai-codex/gpt-6.3-astra', '--from', source, code=1,
        )
        self.assertFalse((self.root / 'state' / 'dispatch' / 'limited.json').exists())

    # Factory stage log: launch.py writes the stage changes and events itself.

    def logged(self):
        prefix = '- Stage log: '
        return [json.loads(line[len(prefix):]) for line in self.loop.read_text().splitlines()
                if line.startswith(prefix)]

    def stages(self):
        return [(e['from'], e['to'], e['graph']) for e in self.logged() if e['kind'] == 'stage']

    def events(self):
        return [(e['event'], e['stage']) for e in self.logged() if e['kind'] == 'event']

    def docket_stage(self, ticket='demo-1'):
        path = self.root/'stages.json'
        return json.loads(path.read_text()).get(ticket) if path.exists() else None

    def retired_loop(self, *steps):
        """A previous build of demo-1, retired: worktree and branch gone, its log kept."""
        lines = ['# Loop: demo-1\n\n', '- Build name: old-build\n', '- Tickets: demo-1\n',
                 f'- Worktree: {self.root}/old-build\n', '- Branch: feat/old\n', '- Base SHA: abc\n',
                 '- Coordinator: t1\n', '- Terminal: t1\n']
        for frm, to in steps:
            entry = dict(at='2026-12-18T10:00:00Z', kind='stage', to=to, graph='allowed',
                         reason='r', evidence='e', foreman='t1')
            entry['from'] = frm
            lines.append('- Stage log: ' + json.dumps(entry) + '\n')
        self.docs.mkdir(parents=True)
        self.loop.write_text(''.join(lines))
        (self.root/'stages.json').write_text(json.dumps({'demo-1': steps[-1][1]}))
        return ''.join(lines[8:])

    def test_go_logs_select_prepare_build(self):
        self.assert_go_launches('anthropic/claude-haiku-5-5')
        self.assertEqual(self.stages(), [('start', 'select', 'allowed'), ('select', 'prepare', 'allowed'),
                                         ('prepare', 'build', 'allowed')])
        self.assertEqual({e['foreman'] for e in self.logged()}, {'t75'})
        self.assertEqual(self.docket_stage(), 'build')

    def start_design_round(self):
        self.env.update(MARKED='demo-1', READY=json.dumps([dict(id='demo-1', pickup='needs_design', why='missing')]),
                        CAPACITY=json.dumps(dict(running=0, next=[], status='available', remaining=1)))
        self.prepare()
        self.fill('Design round: mockups only')
        result = subprocess.run([sys.executable, SCRIPT, 'start', 'demo-1'], env=self.env, cwd=self.repo,
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stderr

    def test_design_round_start_logs_design(self):
        self.start_design_round()
        self.assertEqual([s[1] for s in self.stages()], ['select', 'prepare', 'design'])
        self.assertEqual(self.docket_stage(), 'design')

    def test_design_stage_refused_once_is_logged_without_manual_recovery(self):
        self.env['DESIGN_STAGE_FAILURE'] = 'once'
        err = self.start_design_round()
        self.assertEqual(self.stages()[-1], ('prepare', 'design', 'allowed'), err)
        self.assertEqual([s[1] for s in self.stages()].count('design'), 1)
        self.assertEqual(self.docket_stage(), 'design')
        self.assertNotIn('log these by hand', err)
        self.assertEqual(self.design_stage_attempts(), 2)

    def design_stage_attempts(self):
        calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        return calls.count(['docket', 'stage', 'demo-1', 'design'])

    def test_design_stage_set_before_a_failed_exit_is_logged_without_another_write(self):
        self.env['DESIGN_STAGE_FAILURE'] = 'after-write'
        err = self.start_design_round()
        self.assertEqual(self.stages()[-1], ('prepare', 'design', 'allowed'), err)
        self.assertEqual(self.docket_stage(), 'design')
        self.assertNotIn('log these by hand', err)
        self.assertEqual(self.design_stage_attempts(), 1)

    def test_design_stage_set_by_a_retry_that_exits_nonzero_is_logged(self):
        self.env['DESIGN_STAGE_FAILURE'] = 'after-retry'
        err = self.start_design_round()
        self.assertEqual(self.stages()[-1], ('prepare', 'design', 'allowed'), err)
        self.assertEqual(self.docket_stage(), 'design')
        self.assertNotIn('log these by hand', err)
        self.assertEqual(self.design_stage_attempts(), 2)

    def test_design_stage_does_not_retry_over_a_different_stage(self):
        self.env['DESIGN_STAGE_FAILURE'] = 'changed'
        err = self.start_design_round()
        self.assertEqual(self.stages()[-1], ('select', 'prepare', 'allowed'))
        self.assertEqual(self.docket_stage(), 'build')
        self.assertEqual(self.design_stage_attempts(), 1)
        self.assertIn("docket stage changed from 'prepare' to 'build', not 'design'", err)

    def test_design_stage_persistent_refusal_reports_docket_errors_before_recovery(self):
        self.env['DESIGN_STAGE_FAILURE'] = 'always'
        err = self.start_design_round()
        self.assertEqual(self.stages()[-1], ('select', 'prepare', 'allowed'))
        self.assertEqual(self.docket_stage(), 'prepare')
        report = err.rsplit('stage log not written for demo-1:', 1)[-1]
        separator = '\nlog these by hand, in order:\n'
        self.assertIn(separator, report)
        errors, commands = report.split(separator, 1)
        for attempt in (1, 2):
            self.assertIn(f'error: stage refusal {attempt}\n  stage lock is busy\nTry: docket stage --help', errors)
        self.assertIn('loop_record.py" stage demo-1 --to design', commands)
        self.assertEqual(self.design_stage_attempts(), 2)

    def test_go_self_logs_select_prepare_build(self):
        self.go('--self', '--design', 'none')
        self.assertEqual([s[:2] for s in self.stages()],
                         [('start', 'select'), ('select', 'prepare'), ('prepare', 'build')])

    def test_fix_round_logs_review_correct_then_correct_review(self):
        self.live_build('idle')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual([s[:2] for s in self.stages()[-2:]], [('build', 'review'), ('review', 'correct')])
        (self.repo/'sent').unlink()
        (self.docs/'report-r2.md').write_text('second report')
        self.env.update(BRIEF_SUFFIX='-r3', REPORT_SUFFIX='-r3')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual([s[:2] for s in self.stages()[-2:]], [('correct', 'review'), ('review', 'correct')])
        self.assertTrue(all(s[2] == 'allowed' for s in self.stages()))
        self.assertEqual(self.docket_stage(), 'correct')

    def test_round_records_the_review_findings_for_the_round_head(self):
        self.live_build('idle')
        head = self.git('rev-parse', 'HEAD', cwd=self.tree)
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.cli('round', 'demo-1', '--from', source)
        entries = [e for e in self.logged() if e['kind'] == 'check']
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        entry.pop('at')
        self.assertEqual(entry, dict(kind='check', check='review', head=head, result='findings',
                                     stage='review', foreman='t76', evidence='~/ticket repo/builds/demo-1/brief-r2.md'))

    def test_sent_back_round_returns_from_review_to_build(self):
        self.live_build('idle')
        head = self.git('rev-parse', 'HEAD', cwd=self.tree)
        self.cli('review-start', 'demo-1')
        self.assertFalse(any(e['kind'] == 'check' for e in self.logged()))
        source = self.root/'sent-back.md'
        source.write_text('## This round\nRerun the failed checks.')
        self.cli('round', 'demo-1', '--sent-back', '--from', source)
        self.assertEqual(self.stages()[-2:], [('build', 'review', 'allowed'), ('review', 'build', 'allowed')])
        self.assertEqual(self.docket_stage(), 'build')
        self.assertIn('"evidence": "~/ticket repo/builds/demo-1/brief-r2.md"', self.loop.read_text())
        checks = [e for e in self.logged() if e['kind'] == 'check']
        self.assertEqual(len(checks), 1)
        entry = checks[0]
        entry.pop('at')
        self.assertEqual(entry, dict(kind='check', check='review', head=head, result='sent-back',
                                     stage='review', foreman='t76', evidence='~/ticket repo/builds/demo-1/brief-r2.md'))

    def test_sent_back_round_waits_in_review_until_its_grant(self):
        self.live_build('idle')
        self.cli('review-start', 'demo-1')
        source = self.root/'sent-back.md'
        source.write_text('## This round\nRerun the failed checks.')
        self.slots('{"state":"waiting"}')
        before = self.loop.read_bytes()
        error = self.cli('round', 'demo-1', '--sent-back', '--from', source, code=2)
        self.assertIn('waiting for a slot', error)
        self.assertIn('round demo-1 --sent-back --from', error)
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertEqual(self.docket_stage(), 'review')
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'run']) for c in self.calls))
        self.grants(('demo-1', 'fix_round', '2099-01-01T00:00:00Z'))
        self.cli('round', 'demo-1', '--sent-back', '--from', source)
        self.assertEqual(self.stages()[-1], ('review', 'build', 'allowed'))
        self.assertEqual(self.docket_stage(), 'build')

    def test_fix_round_after_publish_gates_logs_review_correct(self):
        # Gates passed, no pull request yet: the build is at publish and the builder gets findings.
        self.live_build('idle')
        steps = [('build', 'review'), ('review', 'publish')]
        self.loop.write_text(self.loop.read_text() + ''.join(
            '- Stage log: ' + json.dumps(dict(at='2026-12-19T10:00:00Z', kind='stage', **{'from': f, 'to': t},
                                              graph='allowed', reason='r', evidence='e', foreman='t1')) + '\n'
            for f, t in steps))
        (self.root/'stages.json').write_text(json.dumps({'demo-1': 'publish'}))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual([s[:2] for s in self.stages()[-2:]], [('publish', 'review'), ('review', 'correct')])
        self.assertTrue(all(s[2] == 'allowed' for s in self.stages()))
        self.assertEqual(self.docket_stage(), 'correct')

    def test_fix_round_at_merge_approval_logs_review_correct(self):
        # Sent back before Approve: the pull request is open and the head changes, so it logs correct like integrate.
        self.live_build('idle')
        steps = [('build', 'review'), ('review', 'publish'), ('publish', 'merge-approval')]
        self.loop.write_text(self.loop.read_text() + ''.join(
            '- Stage log: ' + json.dumps(dict(at='2026-12-19T10:00:00Z', kind='stage', **{'from': f, 'to': t},
                                              graph='allowed', reason='r', evidence='e', foreman='t1')) + '\n'
            for f, t in steps))
        (self.root/'stages.json').write_text(json.dumps({'demo-1': 'merge-approval'}))
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the failed check.')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual([s[:2] for s in self.stages()[-2:]], [('merge-approval', 'review'), ('review', 'correct')])
        self.assertTrue(all(s[2] == 'allowed' for s in self.stages()))
        self.assertEqual(self.docket_stage(), 'correct')

    def test_restart_logs_recovery_then_build(self):
        self.failed_start()
        self.assertEqual(self.stages()[-1][1], 'prepare')
        self.cli('restart', 'demo-1', '--model', 'second/model')
        self.assertEqual(self.events(), [('recovery', 'prepare')])
        recovery = self.logged()[-2]
        self.assertEqual((recovery['outcome'], recovery['resume_at']), ('resume', 'build'))
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'build'))

    def move_stages(self, *steps):
        """Append stage moves as if earlier procedures logged them; the last one is the docket stage."""
        self.loop.write_text(self.loop.read_text() + ''.join(
            '- Stage log: ' + json.dumps(dict(at='2026-12-19T10:00:00Z', kind='stage', **{'from': f, 'to': t},
                                              graph='allowed', reason='r', evidence='e', foreman='t1')) + '\n'
            for f, t in steps))
        (self.root/'stages.json').write_text(json.dumps({'demo-1': steps[-1][1]}))

    def last_recovery(self):
        return [e for e in self.logged() if e['kind'] == 'event' and e['event'] == 'recovery'][-1]

    def test_restart_in_fix_round_resumes_at_correct(self):
        self.failed_start()
        self.move_stages(('prepare', 'build'), ('build', 'review'), ('review', 'correct'))
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        self.assertEqual(self.last_recovery()['resume_at'], 'correct')

    def test_restart_in_build_resumes_at_build(self):
        self.failed_start()
        self.move_stages(('prepare', 'build'))
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        self.assertEqual(self.last_recovery()['resume_at'], 'build')

    def test_restart_in_design_round_resumes_at_design(self):
        self.failed_start(design='Design round: mockups only')
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        self.assertEqual(self.last_recovery()['resume_at'], 'design')

    def test_resume_in_fix_round_resumes_at_correct(self):
        self.finished_pi_build()
        self.move_stages(('build', 'review'), ('review', 'correct'))
        self.slots()
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))
        self.assertEqual(self.cli('resume', 'demo-1'), 't10')
        self.assertEqual(self.events(), [('recovery', 'correct')])
        self.assertEqual(self.last_recovery()['resume_at'], 'correct')

    def test_fallback_in_fix_round_logs_correct(self):
        self.limited_build()
        self.move_stages(('build', 'review'), ('review', 'correct'))
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.events(), [('fallback', 'correct')])
        self.assertEqual(self.docket_stage(), 'correct')

    def test_resume_logs_recovery_without_changing_stage(self):
        self.test_resume_pi_build_from_finished_screen()
        self.assertEqual(self.events(), [('recovery', 'build')])
        recovery = self.logged()[-1]
        self.assertEqual((recovery['outcome'], recovery['resume_at']), ('resume', 'build'))
        self.assertEqual(self.stages()[-1][1], 'build')
        self.assertEqual(self.docket_stage(), 'build')

    def test_fallback_logs_event_without_changing_stage(self):
        self.limited_build()
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.events(), [('fallback', 'build')])
        self.assertEqual(self.docket_stage(), 'build')

    def startup_limited_pi_build(self, design=NONE):
        self.env['MODELS'] = GPT_LISTING
        self.prepare('--model', 'anthropic/claude-sonnet-5-5')
        self.fill(design)
        self.env.update(
            GET=json.dumps(dict(state='live', status=dict(app='pi', state='error',
                                                          msg=f'{CREDIT_ERROR}\nSee billing for details.'), turn=1,
                                labels=dict(ticket='demo-1'), cwd=str(self.tree), name='demo-1-build')),
            SCREEN=f'{CREDIT_ERROR}\n───── /tmp ─\n─────\nCurrent model: anthropic/claude-sonnet-5-5',
            AFTER_MODEL='Current model: openai-codex/gpt-6.2-sol',
        )
        self.cli('start', 'demo-1', code=1)
        self.grants(('demo-1', 'resume', '2099-01-01T00:00:00Z'))

    def test_fallback_after_startup_failure_logs_build_once(self):
        self.startup_limited_pi_build()
        self.assertEqual(self.stages()[-1][1], 'prepare')
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.events(), [('fallback', 'prepare')])
        self.assertEqual(self.stages().count(('prepare', 'build', 'allowed')), 1)
        self.assertEqual(self.docket_stage(), 'build')
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def test_fallback_after_a_design_round_logs_design_to_build(self):
        self.retired_loop(('start', 'select'), ('select', 'prepare'), ('prepare', 'design'))
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.startup_limited_pi_build(LINE)
        self.assertEqual(self.stages()[-1], ('prepare', 'design', 'allowed'))
        self.cli('fallback', 'demo-1')
        self.assertEqual(self.stages()[-1], ('design', 'build', 'allowed'))
        self.assertEqual(self.logged()[-1].get('gate'), 'design-question')
        self.assertEqual(self.docket_stage(), 'build')

    def test_fallback_with_failed_pin_records_switch_without_leaving_prepare(self):
        self.startup_limited_pi_build()
        self.assertEqual(self.stages()[-1][1], 'prepare')
        self.env['SCREEN'] += '\nBifrost · on'
        self.env['AFTER_MODEL'] = '───── /tmp ─\n─────\nCurrent model: openai-codex/gpt-6.2-sol\nBifrost · on'
        self.env['AFTER_PIN'] = 'Current model: openai-codex/gpt-6.2-sol\nBifrost · on'
        self.assertIn('unconfirmed pinned model', self.cli('fallback', 'demo-1', code=2))
        self.assertEqual(self.events(), [('fallback', 'prepare')])
        self.assertEqual(self.docket_stage(), 'prepare')
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_hold_limit_logs_hold_on_a_launched_build_only(self):
        self.cli('hold-limit', 'demo-1', 'google-ai-ultra/gemini-4-neon')  # Never launched: nothing to log.
        self.assertFalse(self.loop.exists())
        self.limited_build()
        self.cli('hold-limit', 'demo-1', 'google-ai-ultra/gemini-4-neon', '--reason', 'Ryan waits')
        self.assertEqual(self.events(), [('hold', 'build')])
        hold = self.logged()[-1]
        self.assertEqual((hold['cause'], hold['state'], hold['fact']),
                         ('usage-limit', 'build', 'limit:google-ai-ultra/gemini-4-neon Ryan waits'))
        self.assertEqual(self.docket_stage(), 'build')

    def test_stage_log_failure_warns_without_failing_the_launch(self):
        self.env['STAGE_FAIL'] = '1'
        source = self.root/'fills.md'
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        result = subprocess.run([sys.executable, SCRIPT, 'go', 'demo-1', '--name', 'demo-1-build', '--branch',
                                 'feat/demo-1-launch', '--from', source], env=self.env, cwd=self.repo,
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], 't9')
        self.assertIn('loop_record.py" stage demo-1 --to select', result.stderr)
        self.assertEqual(self.stages(), [])

    def test_prepare_after_a_finished_build_keeps_its_log_and_starts_from_start(self):
        old = self.retired_loop(('start', 'select'), ('select', 'prepare'), ('prepare', 'build'),
                                ('build', 'end'))
        self.prepare()
        text = self.loop.read_text()
        self.assertIn(old, text)
        self.assertIn('- Build name: demo-1-build\n', text)
        self.assertNotIn('old-build', text.replace(old, ''))
        self.assertEqual(self.stages()[-2:], [('start', 'select', 'allowed'), ('select', 'prepare', 'allowed')])

    def test_prepare_real_build_preserves_design_runner_receipts_in_order(self):
        self.retired_loop(('start', 'select'), ('select', 'prepare'), ('prepare', 'design'))
        receipts = [
            '- Runner: {"kind":"agent", "worker":"reviewer", "terminal":"t8", "round":1}',
            '- Runner: {"kind":"result", "worker":"reviewer", "outcome":"pass"}',
            '- Runner: {"kind":"future_receipt", "round":1}',
        ]
        with self.loop.open('a') as record:
            record.write('\n'.join(receipts) + '\n')

        self.prepare()

        self.assertEqual([line for line in self.loop.read_text().splitlines() if line.startswith('- Runner: ')],
                         receipts)

    def test_split_real_build_after_pick_takes_ranked_slot_before_prepare(self):
        self.retired_loop(('start', 'select'), ('select', 'prepare'), ('prepare', 'design'))
        before = self.loop.read_bytes()
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION),
                        READY='[{"id":"demo-1","pickup":"waiting_for_slot"}]')
        self.slots('{"state":"waiting"}')
        source = self.brief_source(LINE)

        self.assertIn('waiting for a slot', self.prepare('--from', source, code=2))
        ask = ['ask', 'demo-1', 'after_pick', '--json']
        self.assertEqual(self.slot_calls(), [ask])
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.brief.exists())

        self.log.write_text('')
        self.slots()
        self.env['GRANT_AFTER_ASK'] = json.dumps(dict(running=0, next=[], granted=[
            dict(ticket='demo-1', job='after_pick', expires='2099-01-01T00:00:00Z', id=42)]))
        self.prepare('--from', source)
        self.assertEqual(self.slot_calls(), [ask])
        self.assertIn('<<FILL: Design>>', self.brief.read_text())
        self.assertFalse(any(call[:2] == ['hc', 'run'] for call in self.calls))
        self.cli('fill', 'demo-1', '--from', source)
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual(self.slot_calls(), [ask, ['redeem', 'demo-1', 'after_pick', '42', '--json']])
        self.assertEqual(self.stages()[-1], ('design', 'build', 'allowed'))

    def test_split_enforced_after_pick_redeems_at_start_not_prepare(self):
        self.retired_loop(('start', 'select'), ('select', 'prepare'), ('prepare', 'design'))
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION),
                        READY='[{"id":"demo-1","pickup":"granted","status":"open"}]')
        self.slots()
        self.enforced_grant('after_pick')
        source = self.brief_source(LINE)
        self.prepare('--from', source)
        self.assertEqual(self.slot_calls(), [])
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.cli('fill', 'demo-1', '--from', source)
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'after_pick', '42', '--json']])
        self.assertIn(['docket', 'update', 'demo-1', '--status', 'in_progress'], self.calls)

    def unlogged_round(self, record=False):
        """A retired design round whose stage log never reached `design`, and an approved pick."""
        self.retired_loop(('start', 'select'), ('select', 'prepare'))
        if record:
            with self.loop.open('a') as loop:
                loop.write('- Design: Design round: mockups only\n- Retiring design tip: abc\n')
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION),
                        READY='[{"id":"demo-1","pickup":"granted","status":"open"}]')
        self.slots()
        return self.brief_source(LINE)

    def redeemed(self):
        return [c[3] for c in self.slot_calls() if c[0] == 'redeem']

    def assert_started_after_pick(self):
        self.assertEqual(self.redeemed(), ['42'])  # the one after_pick grant
        self.assertEqual(self.stages()[-1][1], 'build')

    def test_go_after_unlogged_design_round_uses_after_pick_grant(self):
        source = self.unlogged_round()
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.go('--from', source)
        self.assert_started_after_pick()

    def test_pinned_go_after_unlogged_design_round_redeems_after_pick(self):
        source = self.unlogged_round()
        self.enforced_grant('after_pick')
        self.go('--from', source)
        self.assert_started_after_pick()

    def test_split_prepare_and_start_after_unlogged_design_round(self):
        source = self.unlogged_round()
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.prepare('--from', source)
        self.assertEqual(self.slot_calls(), [])
        self.cli('fill', 'demo-1', '--from', source)
        self.cli('start', 'demo-1')
        self.assert_started_after_pick()

    def test_start_from_prepared_loop_uses_after_pick_grant_and_same_worktree(self):
        source = self.unlogged_round()
        self.prepare()
        self.cli('fill', 'demo-1', '--from', source)
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.log.write_text('')
        self.cli('start', 'demo-1')
        self.assert_started_after_pick()
        self.assertFalse(any(c[:2] == ['git', 'worktree'] and c[2:3] == ['add'] for c in self.calls))

    def test_mixed_bundle_with_a_pick_after_unlogged_design_round_takes_after_pick(self):
        self.unlogged_round()
        self.env['SPECIFIED'] = 'demo-2'
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.go('--self', '--also', 'demo-2', '--design', LINE, '--design', 'specified')
        self.assertEqual(self.redeemed(), ['42'])  # the one after_pick grant

    def test_self_go_after_unlogged_design_round_takes_after_pick(self):
        self.unlogged_round()
        self.grants(('demo-1', 'after_pick', '2099-01-01T00:00:00Z'))
        self.go('--self', '--design', LINE)
        self.assertEqual(self.redeemed(), ['42'])  # the one after_pick grant

    def test_live_round_after_unlogged_design_round_redeems_after_pick(self):
        source = self.picked_live_design()
        self.loop.write_text(''.join(line for line in self.loop.read_text().splitlines(keepends=True)
                                     if not (line.startswith('- Stage log: ')
                                             and json.loads(line[13:]).get('to') in ('design', 'build'))))
        self.enforced_grant('after_pick')
        self.cli('round', 'demo-1', '--from', source)
        self.assertEqual(self.redeemed(), ['42'])  # the one after_pick grant

    def test_recorded_design_round_without_a_grant_asks_for_after_pick(self):
        source = self.unlogged_round(record=True)
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.slots('{"state":"waiting"}')
        self.assertIn('waiting for a slot', self.go('--from', source, code=2))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'after_pick', '--json']])
        self.assertFalse(self.tree.exists())

    def test_prepare_keeps_the_design_round_record_for_start(self):
        source = self.unlogged_round(record=True)
        self.prepare()
        self.cli('fill', 'demo-1', '--from', source)
        self.log.write_text('')
        self.slots('{"state":"waiting"}')
        self.assertIn('waiting for a slot', self.cli('start', 'demo-1', code=2))
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'after_pick', '--json']])

    def test_recorded_design_round_refuses_a_new_grant(self):
        source = self.unlogged_round(record=True)
        self.prepare()
        self.cli('fill', 'demo-1', '--from', source)
        self.grants(('demo-1', 'new', '2099-01-01T00:00:00Z'))
        self.assertIn('granted to new, not after_pick', self.cli('start', 'demo-1', code=2))

    def test_unlogged_design_round_refusals(self):
        source = self.unlogged_round()
        self.prepare()
        unapproved = json.dumps(dict(QUESTION, design_approved=False))
        later, past = '2099-01-01T00:00:00Z', '2000-01-01T00:00:00Z'
        cases = (
            ('no pick', NONE, 'after_pick', later, {'MARKED': ''}, 'granted to after_pick, not new'),
            ('unapproved pick', LINE, 'after_pick', later, {'QUESTION': unapproved}, 'no matching current approval'),
            ('design round', 'Design round: mockups only', 'after_pick', later, {},
             'granted to after_pick, not design_round'),
            ('lapsed', LINE, 'after_pick', past, {}, 'lapsed'),
            ('other job', LINE, 'resume', later, {}, 'granted to resume, not new'),
        )
        self.cli('fill', 'demo-1', '--from', source)
        filled = self.brief.read_text()
        env = dict(self.env)
        for name, design, job, expires, extra, reason in cases:
            with self.subTest(name):
                self.env.clear()
                self.env.update(env, **extra)
                self.brief.write_text(filled.replace(LINE, design))
                self.grants(('demo-1', job, expires))
                self.log.write_text('')
                self.assertIn(reason, self.cli('start', 'demo-1', code=2))
                self.assertEqual(self.slot_calls(), [])
                self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_unlogged_ticket_without_a_round_record_or_grant_keeps_new(self):
        source = self.unlogged_round()
        self.prepare()
        self.cli('fill', 'demo-1', '--from', source)
        self.grants()
        self.log.write_text('')
        self.assertIn('no slot granted for new', self.cli('start', 'demo-1', code=2))
        self.assertEqual(self.slot_calls(), [])

    def test_split_mockup_revision_does_not_ask_for_after_pick(self):
        self.retired_loop(('start', 'select'), ('select', 'prepare'), ('prepare', 'design'))
        self.env.update(MARKED='demo-1', READY='[{"id":"demo-1","pickup":"granted"}]')
        self.slots()
        self.grants(('demo-1', 'design_round', '2099-01-01T00:00:00Z'))
        source = self.brief_source('Design round: mockups only')

        self.prepare('--from', source)
        self.cli('fill', 'demo-1', '--from', source)
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual(self.slot_calls(), [['redeem', 'demo-1', 'design_round', '42', '--json']])

    def test_real_build_after_a_design_round_logs_design_to_build(self):
        self.retired_loop(('start', 'select'), ('select', 'prepare'), ('prepare', 'design'))
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.prepare()
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'design'))
        self.fill(LINE)
        self.cli('start', 'demo-1')
        self.assertEqual(self.stages()[-1], ('design', 'build', 'allowed'))
        self.assertEqual(self.logged()[-1].get('gate'), 'design-question')
        self.assertEqual(self.docket_stage(), 'build')

    def test_work_branch_refuses_unrecognized_branch_names(self):
        remote = self.root / 'origin.git'
        self.git('init', '-q', '--bare', '-b', 'main', remote)
        self.git('remote', 'add', 'origin', remote)
        self.git('push', '-q', 'origin', 'main')
        self.git('switch', '-qc', 'work')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'integration', '--allow-empty')
        self.git('push', '-q', 'origin', 'work')
        self.git('switch', '-q', 'main')
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'

        # prepare refuses with nothing created.
        for bad in ('my-change', 'feat/demo-1', 'feat/other-1-change'):
            with self.subTest(cmd='prepare', branch=bad):
                out = self.prepare(branch=bad, code=2)
                self.assertIn('<kind>/<ticket-id>-<slug>', out)
                self.assertIn('fix/demo-1-my-change', out)
                self.assertFalse(self.tree.exists())
                self.assertFalse(self.loop.exists())
                self.assertFalse(self.brief.exists())
                self.assertEqual(self.git('branch', '--list', bad), '')

        # --self refuses with nothing created.
        out = self.prepare('--self', '--design', 'none', branch='my-change', code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/demo-1-my-change', out)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.loop.exists())

        # go refuses with nothing created.
        fills = self.root / 'fills.md'
        fills.write_text('## Goal\nx\n')
        out = self.cli('go', 'demo-1', '--name', 'demo-1-build', '--branch', 'my-change',
                       '--model', 'p/m', '--from', fills, code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/demo-1-my-change', out)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.loop.exists())
        self.assertFalse(self.brief.exists())
        self.assertEqual(self.git('branch', '--list', 'my-change'), '')

    def test_linked_repo_refuses_unrecognized_branch_even_on_default(self):
        code_repo = self.root / 'code'
        self.git('clone', '-q', self.repo, code_repo)
        self.env['BRANCHES'] = json.dumps({
            'work_branch': 'main',
            'default_branch': 'main',
            'code_repo': str(code_repo),
        })
        out = self.prepare(branch='my-change', code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/demo-1-my-change', out)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.loop.exists())

    def test_default_branch_unlinked_allows_arbitrary_branch(self):
        self.env['BRANCHES'] = '{"work_branch":"main","default_branch":"main"}'
        self.prepare(branch='my-change')
        self.assertEqual(self.git('branch', '--show-current', cwd=self.tree), 'my-change')

    def test_round_three_replaces_previous_terminal_and_starts(self):
        self.live_build('idle')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        (self.docs/'report-r2.md').write_text('round 2 report\n')
        (self.repo/'sent').unlink(missing_ok=True)
        self.env.update(BRIEF_SUFFIX='-r3', REPORT_SUFFIX='-r3')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.assertEqual(self.brief, self.docs/'brief-r3.md')
        loop = self.loop.read_text()
        self.assertEqual(loop.count('- Previous terminal:'), 1)
        self.assertIn('- Previous terminal: t9\n', loop)
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual([c for c in self.calls if c[:2] == ['hc', 'send']][-1],
                         ['hc', 'send', 't9', self.prompt(self.brief)])

    def test_first_launch_claims_only_unclaimed_build_tickets_after_confirmation(self):
        self.prepare('--also', 'demo-2', 'demo-3', 'demo-4')
        self.fill()
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='unclaimed'),
                                        dict(id='demo-2', pickup='building'),
                                        dict(id='demo-3', pickup='unclaimed'),
                                        dict(id='demo-5', pickup='unclaimed')])
        self.cli('start', 'demo-1')
        self.assertEqual([c for c in self.calls if c[:3] == ['hc', 'get', 't9'] or c[:2] == ['docket', 'update']], [
            ['hc', 'get', 't9', '--json'],
            ['hc', 'get', 't9', '--json'],
            ['docket', 'update', 'demo-1', '--status', 'in_progress'],
            ['docket', 'update', 'demo-3', '--status', 'in_progress'],
        ])

    def test_claude_start_keeps_go_and_capacity_checks(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.prepare('--model', 'claude:claude-sonnet-5-6')
        self.fill()
        for change in (dict(READY='[{"id":"demo-1","pickup":"held"}]'), dict(READY='[]'),
                       dict(CAPACITY='{"running":0,"next":[]}'), dict(CAPACITY='{"status":"parked"}')):
            with self.subTest(change=change):
                before = dict(self.env)
                self.env.update(change)
                self.cli('start', 'demo-1', code=2)
                self.env = before
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertFalse((self.root/'.claude.json').exists())

    def test_claude_unreadable_trust_config_stops_before_launch(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.prepare('--model', 'claude:claude-sonnet-5-6')
        self.fill()
        (self.root/'.claude.json').write_text('{broken')
        self.assertIn('cannot read', self.cli('start', 'demo-1', code=2))
        self.assertNotIn('- Launch: attempted', self.loop.read_text())
        self.assertEqual((self.root/'.claude.json').read_text(), '{broken')
        (self.root/'.claude.json').unlink()
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_claude_unconfirmed_start_is_not_retried(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.prepare('--model', 'claude:claude-sonnet-5-6')
        self.fill()
        self.env['GET'] = '{"state":"finished","turn":0,"status":null}'
        self.assertIn('startup unconfirmed', self.cli('start', 'demo-1', code=1))
        self.assertIn('already attempted', self.cli('start', 'demo-1', code=2))

    def test_pi_pinned_start_sends_prompt_and_claims_ticket(self):
        self.prepare('--model', 'agy/gemini-4-neon')
        self.fill()
        self.env['SCREEN_SEQ'] = json.dumps(['(agy) gemini-4-neon • medium\n● Bifrost · pinned\n'])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', 'agy/gemini-4-neon'])
        self.assertFalse(any(c[:2] == ['hc', 'keys'] for c in self.calls))
        send_cmd = ['hc', 'send', 't9', self.prompt(self.brief)]
        claim_cmd = ['docket', 'update', 'demo-1', '--status', 'in_progress']
        self.assertIn(send_cmd, self.calls)
        self.assertIn(claim_cmd, self.calls)
        self.assertLess(self.calls.index(send_cmd), self.calls.index(claim_cmd))

    def test_pi_right_model_bifrost_on_pins_then_sends_prompt_and_claims(self):
        self.prepare('--model', 'anthropic/claude-opus-5-5')
        self.fill()
        self.env['SCREEN_SEQ'] = json.dumps([
            '(anthropic) claude-opus-5-5 • high\n● Bifrost · on\n',
            '(anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n',
        ])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        keys_calls = [c for c in self.calls if c[:2] == ['hc', 'keys']]
        self.assertEqual(keys_calls, launch_mod.bifrost_pin_commands('t9'))
        send_cmd = ['hc', 'send', 't9', self.prompt(self.brief)]
        claim_cmd = ['docket', 'update', 'demo-1', '--status', 'in_progress']
        self.assertIn(send_cmd, self.calls)
        self.assertIn(claim_cmd, self.calls)
        last_key_idx = max(i for i, c in enumerate(self.calls) if c[:2] == ['hc', 'keys'])
        self.assertLess(last_key_idx, self.calls.index(send_cmd))
        self.assertLess(self.calls.index(send_cmd), self.calls.index(claim_cmd))

    def test_pi_trust_prompt_refused_session_only_before_prompt_and_claim(self):
        self.prepare('--model', 'agy/gemini-4-neon')
        self.fill()
        self.env['SCREEN_SEQ'] = json.dumps([
            'Trust project folder?\n1. Trust\n5. Do not trust (this session only)\n',
            '(agy) gemini-4-neon • medium\n● Bifrost · pinned\n',
        ])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        trust_cmd = ['hc', 'keys', 't9', '--', 'down', 'down', 'down', 'down', 'enter']
        send_cmd = ['hc', 'send', 't9', self.prompt(self.brief)]
        claim_cmd = ['docket', 'update', 'demo-1', '--status', 'in_progress']
        self.assertIn(trust_cmd, self.calls)
        self.assertIn(send_cmd, self.calls)
        self.assertIn(claim_cmd, self.calls)
        self.assertLess(self.calls.index(trust_cmd), self.calls.index(send_cmd))
        self.assertLess(self.calls.index(send_cmd), self.calls.index(claim_cmd))

    def test_pi_wrong_model_stays_wrong_unconfirmed_no_send_no_claim(self):
        self.prepare('--model', 'anthropic/claude-opus-5-5')
        self.fill()
        self.env['SCREEN_SEQ'] = json.dumps([
            '(openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n',
        ])
        self.cli('start', 'demo-1', code=1)
        self.assertEqual(
            [c for c in self.calls if c[:2] == ['hc', 'keys']],
            launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5'),
        )
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))
        self.assertIn('model=openai-codex/gpt-6.3-astra pin=on', self.loop.read_text())

    def test_map_start_refused_with_owner_planning_message(self):
        self.prepare()
        self.fill()
        self.env.update(
            READY='[{"id":"demo-1","pickup":"map","hold":null,"labels":[],"stale_claim":false,"status":"open","title":"Map","why":null}]',
            CAPACITY='{"status":"available","running":0,"remaining":1,"next":["demo-1"],"granted":[]}',
        )
        err = self.cli('start', 'demo-1', code=2)
        self.assertIn('map', err)
        self.assertIn('planning', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_consumer_contract_v1_fields_and_pickups_on_start(self):
        contract = json.loads(Path(__file__).resolve().with_name('consumer_contract.json').read_text())
        ready_fields = contract['launcher_fields']['ready --go']
        cap_fields = contract['launcher_fields']['capacity']
        granted_fields = contract['launcher_fields']['capacity.granted[]']
        self.assertIn('state', contract['launcher_fields']['slot ask'])
        for field in ('hold', 'id', 'labels', 'pickup', 'stale_claim', 'status', 'title', 'why'):
            self.assertIn(field, ready_fields)
        for field in ('granted', 'ids', 'next', 'remaining', 'running', 'status'):
            self.assertIn(field, cap_fields)
        for field in ('expires', 'job', 'ticket'):
            self.assertIn(field, granted_fields)
        self.prepare()
        self.fill()
        for pickup in contract['pickup_values']:
            if pickup in ('unclaimed', 'granted', 'waiting_for_slot'):
                continue
            with self.subTest(pickup=pickup):
                row = {
                    'id': 'demo-1', 'pickup': pickup, 'hold': None, 'labels': [],
                    'stale_claim': False, 'status': 'open', 'title': 'Demo',
                    'why': 'missing' if pickup == 'needs_design' else None,
                }
                capacity = {
                    'status': 'available', 'running': 0, 'remaining': 1,
                    'ids': [], 'next': [], 'granted': [],
                }
                self.env['READY'] = json.dumps([row])
                self.env['CAPACITY'] = json.dumps(capacity)
                self.cli('start', 'demo-1', code=2)
                self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        for pickup in ('unclaimed', 'granted', 'waiting_for_slot'):
            with self.subTest(pickup=pickup):
                case = LaunchTest('test_go')
                case.setUp()
                try:
                    case.prepare()
                    case.fill()
                    row = {
                        'id': 'demo-1', 'pickup': pickup, 'hold': None, 'labels': [],
                        'stale_claim': False, 'status': 'open', 'title': 'Demo', 'why': None,
                    }
                    granted_row = {'ticket': 'demo-1', 'job': 'new', 'expires': '2026-12-22T18:00:00Z'}
                    capacity = {
                        'status': 'available', 'running': 0, 'remaining': 1,
                        'ids': [], 'next': ['demo-1'],
                        'granted': [granted_row] if pickup == 'granted' else [],
                    }
                    case.env['READY'] = json.dumps([row])
                    case.env['CAPACITY'] = json.dumps(capacity)
                    self.assertIn('t9', case.cli('start', 'demo-1'))
                finally:
                    case.tearDown()
                    case.doCleanups()

    def test_first_launch_claims_granted_and_slot_waiting_tickets(self):
        self.prepare('--also', 'demo-2', 'demo-3')
        self.fill()
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='granted', status='open'),
                                        dict(id='demo-2', pickup='waiting_for_slot', status='open'),
                                        dict(id='demo-3', pickup='waiting_for_slot', status='in_progress')])
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertEqual([c for c in self.calls if c[:2] == ['docket', 'update']], [
            ['docket', 'update', 'demo-1', '--status', 'in_progress'],
            ['docket', 'update', 'demo-2', '--status', 'in_progress'],
        ])

    def round_on(self, model, code=0):
        source = self.root / 'findings.md'
        source.write_text('## This round\nSwitch model.\n')
        return self.cli('round', 'demo-1', '--from', source, '--model', model, code=code)

    def test_round_with_model_starts_a_new_terminal_on_it(self):
        self.park('--model', 'first/model')
        self.log.write_text('')
        self.assertEqual(self.round_on('claude:claude-opus-5-6').splitlines()[-1], 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('claude'):][:3], ['claude', '--model', 'claude-opus-5-6'])
        loop = self.loop.read_text()
        self.assertIn('- Harness: claude\n- Model: claude-opus-5-6\n', loop)
        self.assertIn('- Switch model: claude:claude-opus-5-6\n', loop)

    def test_round_with_model_never_changes_a_live_claude_build(self):
        self.live_build('done', '--model', 'claude:claude-sonnet-5-6')
        before = self.loop.read_bytes()
        error = self.round_on('claude:claude-opus-5-6', code=2)
        self.assertIn('stop that terminal', error)
        self.assertIn('--model claude:claude-opus-5-6', error)
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send'], ['hc', 'keys']) for c in self.calls))

    def test_round_model_needs_findings(self):
        self.park()
        self.assertIn('--model needs --from', self.cli('round', 'demo-1', '--model', 'first/model', code=2))

    def test_codex_harness_reads_bare_models_as_slugs(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.prepare()
        self.assertIn('- Harness: codex\n- Model: gpt-6.3-astra\n', self.loop.read_text())
        self.assertNotIn('Model policy', self.loop.read_text())

    def test_codex_harness_refuses_another_harness(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.assertIn('unset COORDINATOR_HARNESS', self.prepare('--model', 'claude:claude-sonnet-5-6', code=2))
        self.assertFalse(self.loop.exists() or self.tree.exists())

    def test_unqualified_pi_model_refused_at_round_and_restart(self):
        self.park()
        before = self.loop.read_bytes()
        self.assertIn('provider/model', self.round_on('gpt-6.3-astra', code=2))
        self.assertIn('provider/model', self.cli('restart', 'demo-1', '--model', 'gpt-6.3-astra', code=2))
        self.assertEqual(self.loop.read_bytes(), before)


class RoundPickupTest(unittest.TestCase):
    # check_round_pickup is pure; load launch.py's namespace instead of running the CLI.
    def check(self, pickup, in_next, live, kind=None):
        import runpy
        namespace = runpy.run_path(str(SCRIPT), run_name='launch_under_test')
        stalled = {'accounted': {'kind': kind}} if kind else None
        namespace['check_round_pickup']('demo-1', {'pickup': pickup}, {'status': 'open'}, stalled, live, in_next)

    def test_granted_with_live_build_allowed(self):
        self.check('granted', in_next=False, live='t9', kind='turn_ended')
        self.check('granted', in_next=True, live='t9', kind=None)

    def test_waiting_in_next_with_live_build_allowed(self):
        self.check('waiting_for_slot', in_next=True, live='t9', kind='waiting_for_slot')

    def test_waiting_not_in_next_refused(self):
        with self.assertRaisesRegex(ValueError, 'cannot resume pickup waiting_for_slot'):
            self.check('waiting_for_slot', in_next=False, live='t9', kind='waiting_for_slot')

    def test_granted_neither_next_nor_live_refused(self):
        with self.assertRaisesRegex(ValueError, 'cannot resume pickup granted'):
            self.check('granted', in_next=False, live=None, kind=None)

    def test_map_refused_with_owner_planning_message(self):
        with self.assertRaisesRegex(ValueError, 'map.*planning'):
            self.check('map', in_next=False, live=None, kind=None)

    def test_consumer_contract_v1_pickups_through_round_check(self):
        contract = json.loads(Path(__file__).resolve().with_name('consumer_contract.json').read_text())
        self.assertEqual(contract['version'], 1)
        self.assertEqual(len(contract['pickup_values']), 13)
        fields = contract['launcher_fields']
        self.assertEqual(
            set(fields),
            {'ready --go', 'capacity', 'capacity.granted[]', 'slot ask'},
        )
        allowed_without_live = {'unclaimed'}
        for pickup in contract['pickup_values']:
            with self.subTest(pickup=pickup):
                if pickup in allowed_without_live:
                    self.check(pickup, in_next=False, live=None, kind=None)
                else:
                    pattern = 'map.*planning' if pickup == 'map' else 'cannot resume'
                    with self.assertRaisesRegex(ValueError, pattern):
                        self.check(pickup, in_next=False, live=None, kind=None)


sys.path.insert(0, str(SCRIPT.parent))
import launch as launch_mod


class PiStartupUnitTest(unittest.TestCase):
    def test_parse_pi_status_pinned(self):
        screen = (
            '~/dev/skills-sk-c8i (fix/sk-c8i-pin-pi-model)\n'
            '↑0 ↓0 0.0%/200k                 (agy) gemini-4-neon • medium\n'
            '● Bifrost · pinned\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen), ('agy', 'gemini-4-neon', 'pinned'))

    def test_parse_pi_status_bifrost_on_and_classifier_off(self):
        screen = (
            '↑0 ↓0 0.0%/200k           (anthropic) claude-opus-5-5 • high\n'
            '● Bifrost · on\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen), ('anthropic', 'claude-opus-5-5', 'on'))

        screen2 = (
            '(anthropic) claude-opus-5-5 • high\n'
            '● Bifrost · on · classifier off\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen2), ('anthropic', 'claude-opus-5-5', 'on'))

    def test_parse_pi_status_without_bifrost_or_status(self):
        screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n'
        self.assertEqual(launch_mod.parse_pi_status(screen), ('anthropic', 'claude-opus-5-5', None))

        trust_screen = (
            'Trust project folder?\n'
            '  1. Trust\n'
            '  5. Do not trust (this session only)\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(trust_screen), (None, None, None))

    def test_parse_pi_status_uses_bottom_footer_and_handles_no_thinking_level(self):
        screen = (
            'earlier log: (openai-codex) gpt-6.3-astra • low\n'
            '● Bifrost · on\n'
            'some output\n'
            '(provider) test\n'
            'Bifrost · pinned\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen), ('provider', 'test', 'pinned'))

    def test_status_matches_qualified_and_unqualified(self):
        parsed = launch_mod.PiStatus('anthropic', 'claude-opus-5-5', 'pinned')
        self.assertTrue(launch_mod.status_matches(parsed, 'anthropic/claude-opus-5-5'))
        self.assertFalse(launch_mod.status_matches(parsed, 'openai-codex/claude-opus-5-5'))
        self.assertFalse(launch_mod.status_matches(parsed, 'anthropic/claude-sonnet-4'))
        self.assertTrue(launch_mod.status_matches(parsed, 'claude-opus-5-5'))
        self.assertFalse(launch_mod.status_matches(launch_mod.PiStatus(None, None, None), 'claude-opus-5-5'))

    def test_trust_prompt_detection_and_command(self):
        self.assertTrue(launch_mod.has_trust_prompt('Trust project folder?\n5. Do not trust (this session only)\n'))
        self.assertFalse(launch_mod.has_trust_prompt('(agy) gemini-4-neon • medium\n● Bifrost · pinned\n'))
        self.assertEqual(
            launch_mod.trust_prompt_command('t9'),
            ['hc', 'keys', 't9', '--', 'down', 'down', 'down', 'down', 'enter'],
        )

    def test_model_switch_commands_use_hc_keys_with_two_enters(self):
        cmds = launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5')
        self.assertEqual(
            cmds,
            [
                ['hc', 'keys', 't9', '--', '/', 'm', 'o', 'd', 'e', 'l', 'space',
                 *'anthropic/claude-opus-5-5'],
                ['hc', 'keys', 't9', 'enter'],
                ['hc', 'keys', 't9', 'enter'],
            ],
        )

    def test_bifrost_pin_commands_type_slash_command_then_enter(self):
        self.assertEqual(
            launch_mod.bifrost_pin_commands('t9'),
            [
                ['hc', 'keys', 't9', '--', '/', 'b', 'i', 'f', 'r', 'o', 's', 't', 'space', 'p', 'i', 'n'],
                ['hc', 'keys', 't9', 'enter'],
            ],
        )

    def test_classify_startup_splits_right_model_unpinned_from_wrong_model(self):
        right_on = '(anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        right_pinned = '(anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n'
        wrong_on = '(openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n'
        no_bifrost = '(anthropic) claude-opus-5-5 • high\n'
        model = 'anthropic/claude-opus-5-5'
        cases = [
            (right_on, 'pin-current'),
            (right_pinned, 'pinned'),
            (wrong_on, 'needs-pin'),
            # No Bifrost status line: the command may not exist, so type nothing.
            (no_bifrost, 'waiting'),
        ]
        for screen, expected in cases:
            with self.subTest(screen=screen):
                event, _ = launch_mod.classify_startup(
                    'booting', 'live', 'idle', 0, 0, False, screen=screen, expected_model=model,
                )
                self.assertEqual(event, expected)

    def test_pin_steps_in_startup_table(self):
        cases = [
            ('booting', 'pin-current', ('pinning', 'pin-command')),
            ('trust-answered', 'pin-current', ('pinning', 'pin-command')),
            ('switching', 'pin-current', ('pinning', 'pin-command')),
            ('pinning', 'pinned', ('pending', 'send-prompt')),
            ('pinning', 'pin-current', ('pinning', 'wait')),
            ('pinning', 'needs-pin', ('pinning', 'wait')),
            ('pinning', 'trust-prompt', ('pinning', 'wait')),
            ('pinning', 'waiting', ('pinning', 'wait')),
            ('pinning', 'not-live', ('unconfirmed', 'diagnose')),
            ('pinning', 'deadline', ('unconfirmed', 'diagnose')),
            ('pinning', 'active', ('invalid', 'refuse')),
        ]
        for phase, event, expected in cases:
            with self.subTest(phase=phase, event=event):
                self.assertEqual(launch_mod.startup_step(phase, event), expected)

    def test_startup_table_transitions_and_refusals(self):
        cases = [
            ('booting', 'trust-prompt', ('trust-answered', 'refuse-trust')),
            ('booting', 'pinned', ('pending', 'send-prompt')),
            ('booting', 'needs-pin', ('switching', 'switch-model')),
            ('booting', 'waiting', ('booting', 'wait')),
            ('booting', 'not-live', ('unconfirmed', 'diagnose')),
            ('booting', 'deadline', ('unconfirmed', 'diagnose')),
            ('trust-answered', 'trust-prompt', ('trust-answered', 'wait')),
            ('trust-answered', 'pinned', ('pending', 'send-prompt')),
            ('trust-answered', 'needs-pin', ('switching', 'switch-model')),
            ('trust-answered', 'waiting', ('trust-answered', 'wait')),
            ('trust-answered', 'not-live', ('unconfirmed', 'diagnose')),
            ('trust-answered', 'deadline', ('unconfirmed', 'diagnose')),
            ('switching', 'pinned', ('pending', 'send-prompt')),
            ('switching', 'needs-pin', ('switching', 'wait')),
            ('switching', 'waiting', ('switching', 'wait')),
            ('switching', 'trust-prompt', ('switching', 'wait')),
            ('switching', 'not-live', ('unconfirmed', 'diagnose')),
            ('switching', 'deadline', ('unconfirmed', 'diagnose')),
            ('pending', 'active', ('confirmed', 'hold')),
            ('pending', 'idle', ('pending', 'wait')),
            ('pending', 'not-live', ('unconfirmed', 'diagnose')),
            ('pending', 'deadline', ('unconfirmed', 'diagnose')),
        ]
        for phase, event, expected in cases:
            with self.subTest(phase=phase, event=event):
                self.assertEqual(launch_mod.startup_step(phase, event), expected)
        # Every non-terminal state has a path to both settled states.
        non_terminal = {state for state, _ in launch_mod.STARTUP}
        for start_state in non_terminal:
            seen, stack = {start_state}, [start_state]
            while stack:
                cur = stack.pop()
                for (src, _), (dst, _) in launch_mod.STARTUP.items():
                    if src == cur and dst not in seen:
                        seen.add(dst)
                        stack.append(dst)
            self.assertIn('confirmed', seen)
            self.assertIn('unconfirmed', seen)
        for phase, event in [('booting', 'active'), ('pending', 'pinned'),
                             ('confirmed', 'active'), ('unconfirmed', 'pinned'),
                             ('booting', 'unknown')]:
            with self.subTest(refused=(phase, event)):
                self.assertEqual(launch_mod.startup_step(phase, event), ('invalid', 'refuse'))

    def test_startup_table_random_sequences_preserve_invariants(self):
        import random
        rng = random.Random(42)
        all_events = ('trust-prompt', 'pinned', 'pin-current', 'needs-pin', 'waiting',
                      'active', 'idle', 'not-live', 'deadline')
        for _ in range(100):
            phase = 'booting'
            effects = []
            for _ in range(25):
                event = rng.choice(all_events)
                nxt, effect = launch_mod.startup_step(phase, event)
                if effect == 'refuse':
                    self.assertEqual(nxt, 'invalid')
                    continue
                effects.append((phase, event, nxt, effect))
                if effect == 'send-prompt':
                    self.assertEqual(event, 'pinned')
                phase = nxt
                if phase in ('confirmed', 'unconfirmed'):
                    break
            self.assertLessEqual(sum(e == 'refuse-trust' for _, _, _, e in effects), 1)
            self.assertLessEqual(sum(e == 'switch-model' for _, _, _, e in effects), 1)
            self.assertLessEqual(sum(e == 'send-prompt' for _, _, _, e in effects), 1)
            self.assertLessEqual(sum(e == 'pin-command' for _, _, _, e in effects), 1)
            if phase in ('confirmed', 'unconfirmed'):
                for event in all_events:
                    self.assertEqual(launch_mod.startup_step(phase, event), ('invalid', 'refuse'))

    def run_confirm(self, gets, screens, *, pi_model, prompt='Read brief.md and do what it says.',
                    ticks=None):
        import io
        from unittest import mock
        calls = []
        get_iter = iter(gets)
        screen_iter = iter(screens)
        last_get = gets[-1]
        last_screen = screens[-1] if screens else ''
        clock = iter(ticks or [0.1 * i for i in range(200)])

        def fake_output(*args, **kwargs):
            calls.append(list(args))
            if args[:2] == ('hc', 'get'):
                nonlocal last_get
                last_get = next(get_iter, last_get)
                return json.dumps(last_get)
            if args[:2] == ('hc', 'read'):
                nonlocal last_screen
                last_screen = next(screen_iter, last_screen)
                return last_screen
            if args[:2] in (('hc', 'keys'), ('hc', 'send'), ('hc', 'wait')):
                return ''
            raise AssertionError(f'unexpected command: {args}')

        record = io.StringIO()
        with mock.patch.object(launch_mod, 'output', side_effect=fake_output), \
                mock.patch.object(launch_mod.time, 'sleep', return_value=None), \
                mock.patch.object(launch_mod.time, 'monotonic', side_effect=lambda: next(clock)):
            error = None
            try:
                launch_mod.confirm('t9', record, deadline=10.0, pi_model=pi_model, prompt=prompt)
            except ValueError as exc:
                error = str(exc)
        return calls, record.getvalue(), error

    def test_confirm_pinned_start_sends_prompt_and_confirms(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        pinned = '↑0 ↓0 0.0%/200k (agy) gemini-4-neon • medium\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm([idle, working], [pinned], pi_model='agy/gemini-4-neon')
        self.assertIsNone(error)
        self.assertFalse(any(c[:2] == ['hc', 'keys'] for c in calls))
        self.assertIn(['hc', 'send', 't9', 'Read brief.md and do what it says.'], calls)
        self.assertIn('model=agy/gemini-4-neon pin=pinned', log)

    def test_confirm_right_model_bifrost_on_pins_then_sends_prompt(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        on_screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        pinned_screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm(
            [idle, idle, working], [on_screen, pinned_screen],
            pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNone(error)
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.bifrost_pin_commands('t9'),
        )
        last_key_idx = max(i for i, c in enumerate(calls) if c[:2] == ['hc', 'keys'])
        send_idx = calls.index(['hc', 'send', 't9', 'Read brief.md and do what it says.'])
        self.assertLess(last_key_idx, send_idx)
        self.assertIn('pin=on', log)
        self.assertIn('pin=pinned', log)

    def test_confirm_pin_never_shows_leaves_unconfirmed_and_sends_nothing(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        on_screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        calls, log, error = self.run_confirm(
            [idle], [on_screen], pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIn('startup unconfirmed', error)
        self.assertIn('model=anthropic/claude-opus-5-5 pin=on', error)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in calls))
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.bifrost_pin_commands('t9'),
        )

    def test_confirm_wrong_model_switched_then_pinned_then_sends_prompt(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        wrong_on = '↑0 ↓0 0.0%/200k (openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n'
        right_on = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        right_pinned = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm(
            [idle, idle, idle, working], [wrong_on, right_on, right_pinned],
            pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNone(error)
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5')
            + launch_mod.bifrost_pin_commands('t9'),
        )
        last_key_idx = max(i for i, c in enumerate(calls) if c[:2] == ['hc', 'keys'])
        self.assertLess(last_key_idx, calls.index(['hc', 'send', 't9', 'Read brief.md and do what it says.']))

    def test_confirm_wrong_model_stays_wrong_leaves_unconfirmed_and_sends_nothing(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        wrong = '↑0 ↓0 0.0%/200k (openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n'
        calls, log, error = self.run_confirm(
            [idle], [wrong], pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNotNone(error)
        self.assertIn('startup unconfirmed', error)
        self.assertIn('model=openai-codex/gpt-6.3-astra pin=on', error)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in calls))
        # Model switch is attempted at most once, never looped.
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5'),
        )

    def test_confirm_trust_prompt_refused_session_only_then_confirms(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        trust = 'Trust project folder?\n1. Trust\n5. Do not trust (this session only)\n'
        pinned = '(agy) gemini-4-neon • medium\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm(
            [idle, idle, working], [trust, pinned], pi_model='agy/gemini-4-neon',
        )
        self.assertIsNone(error)
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            [['hc', 'keys', 't9', '--', 'down', 'down', 'down', 'down', 'enter']],
        )
        self.assertIn(['hc', 'send', 't9', 'Read brief.md and do what it says.'], calls)
        self.assertIn('trust-prompt', log)

    def test_confirm_no_bifrost_line_stays_unconfirmed_and_sends_nothing(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        no_bifrost = '(anthropic) claude-opus-5-5 • high\n'
        calls, log, error = self.run_confirm(
            [idle], [no_bifrost], pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNotNone(error)
        self.assertIn('startup unconfirmed', error)
        self.assertIn('pin=none', error)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in calls))
        self.assertFalse(any(c[:2] == ['hc', 'keys'] for c in calls))


if __name__ == '__main__':
    unittest.main()
