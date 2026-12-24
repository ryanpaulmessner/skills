"""Host-local usage limits, harness/model specs and evidence from visible screens."""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import sys
import tempfile


STATE = Path(os.getenv('XDG_STATE_HOME') or Path.home()/'.local/state') / 'dispatch'
# The factory owns the builder model, fallback list, complex-slice and stuck-review rules.
FACTORY_DIR = Path(__file__).resolve().parents[3] / 'factory'
CHECK_FACTORY = Path(__file__).resolve().parents[3] / 'scripts' / 'check_factory.py'
MODEL = r'[\w.-]+/[\w./:+-]+'
AGY_MODEL = r'[\w][\w.-]*'
CLAUDE_MODEL = r'[\w][\w.-]*'
CODEX_MODEL = r'[\w][\w.-]*'
HARNESSES = ('pi', 'agy', 'claude', 'codex')


def parse(spec):
    """Split a harness/model spec into (harness, model). Bare provider/model defaults to pi."""
    if not isinstance(spec, str):
        return 'pi', ''
    if spec.startswith('agy:'):
        return 'agy', spec[4:]
    if spec.startswith('claude:'):
        return 'claude', spec[7:]
    if spec.startswith('codex:'):
        return 'codex', spec[6:]
    if spec.startswith('pi:'):
        return 'pi', spec[3:]
    return 'pi', spec


def format_spec(harness, model):
    if harness in ('agy', 'claude', 'codex'):
        return f'{harness}:{model}'
    return model


def valid(spec):
    harness, model = parse(spec)
    if harness == 'agy':
        return bool(re.fullmatch(AGY_MODEL, model))
    if harness == 'claude':
        return bool(re.fullmatch(CLAUDE_MODEL, model))
    if harness == 'codex':
        return bool(re.fullmatch(CODEX_MODEL, model))
    return bool(re.fullmatch(MODEL, model))


def canonical(spec):
    harness, model = parse(spec)
    if not valid(spec):
        raise ValueError('expected provider/model or agy:model')
    return format_spec(harness, model)


def limit_hold_model(reason):
    if not isinstance(reason, str) or not reason.startswith('limit:'):
        return None
    rest = reason[6:]
    if not rest or rest[0].isspace():
        return None
    token = rest.split(None, 1)[0]
    return canonical(token) if valid(token) else None


def pi_catalog():
    listing = subprocess.check_output(['pi', '--list-models'], text=True, stderr=subprocess.PIPE, timeout=15)
    return {f'{parts[0]}/{parts[1]}' for line in listing.splitlines()
            if not line.startswith('No models') and len(parts := line.split()) >= 2
            and parts[:2] != ['provider', 'model'] and re.fullmatch(MODEL, f'{parts[0]}/{parts[1]}')}


def agy_models():
    listing = subprocess.check_output(['agy', 'models'], text=True, stderr=subprocess.PIPE, timeout=15)
    models = {}
    for raw in listing.splitlines():
        clean = raw.rsplit('\r', 1)[-1].strip()
        if not clean:
            continue
        parts = clean.split(None, 1)
        if parts and re.fullmatch(AGY_MODEL, parts[0]):
            models[parts[0]] = parts[1].strip() if len(parts) > 1 else ''
    return models


def agy_catalog():
    return {f'agy:{name}' for name in agy_models()}


def codex_models():
    """Model slugs `codex debug models` lists as selectable. No model call; it reads Codex's catalog."""
    listing = json.loads(subprocess.run(['codex', 'debug', 'models'], capture_output=True, text=True,
                                        timeout=30, check=True).stdout)
    return {row['slug'] for row in listing.get('models', [])
            if isinstance(row, dict) and row.get('visibility') == 'list' and isinstance(row.get('slug'), str)}


def codex_catalog():
    return {f'codex:{name}' for name in codex_models()}


def catalog(harnesses=None):
    requested = ('pi',) if harnesses is None else tuple(dict.fromkeys(harnesses))
    listed = set()
    if 'pi' in requested:
        listed.update(pi_catalog())
    if 'agy' in requested:
        try:
            listed.update(agy_catalog())
        except (OSError, subprocess.SubprocessError) as exc:
            print(f'launch: cannot run agy models: {exc}; skipping agy fallbacks', file=sys.stderr)
    if 'claude' in requested:
        # Claude Code has no model listing; its factory entries count as listed when it is installed.
        if shutil.which('claude'):
            listed.update(entry for entry in order() if valid(entry) and parse(entry)[0] == 'claude')
        else:
            print('launch: claude not on PATH; skipping claude fallbacks', file=sys.stderr)
    if 'codex' in requested:
        try:
            listed.update(codex_catalog())
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            print(f'launch: cannot run codex debug models: {exc}; skipping codex fallbacks', file=sys.stderr)
    return listed


def worker_body():
    """The builder worker file's body: the fixed builder rules that open every build prompt."""
    base = Path(os.getenv('DISPATCH_FACTORY_DIR') or FACTORY_DIR)
    text = (base/'workers/builder/worker.md').read_text().replace('\r\n', '\n')
    match = re.match(r'---\n.*?\n---\n(.*)\Z', text, re.S)
    if not match or not match[1].strip():
        raise ValueError('factory: builder worker.md needs a body with the builder rules')
    return match[1].strip()


def house():
    """Read the builder model and x-house model rules from the factory, refusing a broken factory."""
    base = Path(os.getenv('DISPATCH_FACTORY_DIR') or FACTORY_DIR)
    loader = importlib.util.spec_from_file_location('check_factory', CHECK_FACTORY)
    checker = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(checker)
    errors = checker.check_factory(str(base))
    if errors:
        raise ValueError(f'factory invalid: {errors[0]}')
    worker = checker.parse_frontmatter((base/'workers/builder/worker.md').read_text())
    manifest = checker.parse_yaml_mapping((base/'factory.yaml').read_text())
    models = manifest.get('x-house', {}).get('models') if isinstance(manifest.get('x-house'), dict) else None
    if not isinstance(models, dict):
        raise ValueError('factory: missing x-house.models block in factory.yaml')

    def spec(entry, label):
        if not isinstance(entry, dict) or entry.get('harness') not in HARNESSES or not isinstance(entry.get('model'), str):
            raise ValueError(f'factory: {label} needs harness and model')
        value = format_spec(entry['harness'], entry['model'])
        if not valid(value):
            raise ValueError(f'factory: {label} has invalid model {value}')
        return value

    fallback = models.get('fallback')
    if not isinstance(fallback, list) or not fallback:
        raise ValueError('factory: x-house.models.fallback needs at least one entry')
    complex_slice = models.get('complexSlice')
    step = models.get('stepUp')
    if not isinstance(step, dict) or type(step.get('atFixRound')) is not int or step['atFixRound'] < 1:
        raise ValueError('factory: x-house.models.stepUp.atFixRound must be a positive integer')
    stuck = models.get('stuckReview')
    if not isinstance(stuck, dict) or type(stuck.get('afterFixRounds')) is not int or stuck['afterFixRounds'] < 1:
        raise ValueError('factory: x-house.models.stuckReview.afterFixRounds must be a positive integer')
    selector = re.fullmatch(r'newest (\S+) from pi --list-models (\S+)', str(stuck.get('selector', '')))
    if not selector or selector[1] != selector[2] or stuck.get('harness') != 'pi':
        raise ValueError('factory: stuckReview must be harness pi, selector "newest <query> from pi --list-models <query>"')
    return dict(
        builder=spec(dict(harness=(worker.get('harness') or {}).get('type'),
                          model=(worker.get('harness') or {}).get('model')), 'builder worker harness'),
        source=base/'workers/builder/worker.md',
        fallback=list(dict.fromkeys(spec(entry, 'fallback entry') for entry in fallback)),
        complex=spec(complex_slice, 'x-house.models.complexSlice'),
        complex_fallback=spec((complex_slice or {}).get('fallback'), 'x-house.models.complexSlice.fallback'),
        step_from=spec(step.get('from'), 'x-house.models.stepUp.from'),
        step_to=spec(step.get('to'), 'x-house.models.stepUp.to'),
        step_at=step['atFixRound'],
        stuck_after=stuck['afterFixRounds'],
        stuck_ask=stuck.get('askFirst') is True,
        fable_query=selector[1],
    )


def order():
    return house()['fallback']


def fable_models(query):
    listing = subprocess.check_output(['pi', '--list-models', query], text=True, stderr=subprocess.PIPE, timeout=15)
    rows = [line.split() for line in listing.splitlines()]
    return [f'{row[0]}/{row[1]}' for row in rows
            if len(row) >= 2 and row[:2] != ['provider', 'model'] and re.fullmatch(MODEL, f'{row[0]}/{row[1]}')]


def newest_fable(names, query='fable'):
    """Pick the highest version among listed models whose name contains the query."""
    versions = {name: tuple(int(part) for part in re.findall(r'\d+', name.partition('/')[2]))
                for name in names if query in name.partition('/')[2]}
    if not versions:
        raise ValueError(f'no {query} model listed; raise the stuck-review blocker')
    best = max(versions.values())
    top = sorted(name for name, version in versions.items() if version == best)
    if len(top) != 1:
        raise ValueError(f'ambiguous newest {query} model: {", ".join(top)}')
    return top[0]


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError('invalid usage reset timestamp')
    normalized = re.sub(r'(\.\d+)(?=[Z+-]|$)', lambda m: m[1][:7].ljust(7, '0'), value)
    stamp = datetime.fromisoformat(normalized.replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('usage reset needs a timezone')
    return stamp


def reset_time(error):
    absolute = re.search(r'(?i)reset(?:s| at|s at|_at)?[:= ]+([0-9-]+T[0-9:.]+(?:Z|[+-]\d\d:\d\d))', error)
    if absolute:
        return timestamp(absolute[1]).isoformat()
    relative = re.search(r'(?i)(?:resets? in|try again in|retry after) ~?(\d+) (seconds?|minutes?|hours?)\b', error)
    if relative:
        unit = relative[2].lower().rstrip('s') + 's'
        return (datetime.now(timezone.utc) + timedelta(**{unit: int(relative[1])})).isoformat()
    compact = re.search(r'(?i)(?:resets? in|try again in|retry after) ~?((?:\d+\s*[hms](?![a-z])\s*)+)', error)
    if compact:
        units = {'h': 'hours', 'm': 'minutes', 's': 'seconds'}
        delta = {}
        for value, unit in re.findall(r'(\d+)\s*([hms])(?![a-z])', compact[1], re.I):
            key = units[unit.lower()]
            delta[key] = delta.get(key, 0) + int(value)
        if delta:
            return (datetime.now(timezone.utc) + timedelta(**delta)).isoformat()
    clock = re.search(r'(?i)\bresets?(?: at)? (\d{1,2}):(\d\d) ?([ap])\.?m\b', error)
    if clock and 1 <= int(clock[1]) <= 12 and int(clock[2]) < 60:
        # A clock time without a date is the next one in the host's local zone.
        hour = int(clock[1]) % 12 + (12 if clock[3].lower() == 'p' else 0)
        now = datetime.now().astimezone()
        reset = now.replace(hour=hour, minute=int(clock[2]), second=0, microsecond=0)
        if reset <= now:
            reset = (reset.replace(tzinfo=None) + timedelta(days=1)).astimezone()
        return reset.isoformat()


def limit_state():
    try:
        marks = json.loads((STATE/'limited.json').read_text())
    except FileNotFoundError:
        return {}
    if not isinstance(marks, dict) or any(not isinstance(mark, dict) or 'until' not in mark
                                          for mark in marks.values()):
        raise ValueError('invalid limited.json')
    return marks


def active_limits(marks, now):
    return {name: mark for name, mark in marks.items()
            if mark['until'] is None or timestamp(mark['until']) > now}


def limits():
    return active_limits(limit_state(), datetime.now(timezone.utc))


def cleared_at(mark, now):
    reset = timestamp(mark['reset_at']) if 'reset_at' in mark else None
    until = timestamp(mark['until']) if mark.get('until') is not None else None
    if until is not None and until <= now:
        return max(reset, until) if reset is not None else until
    return reset


def refusal_disposition(mark, observed_at, now):
    cutoff = cleared_at(mark, now)
    if cutoff is None or (observed_at is not None and observed_at > cutoff):
        return 'mark'
    if mark['until'] is None or timestamp(mark['until']) > now:
        return 'keep'
    return 'uncertain' if observed_at is None else 'cleared'


def status_time(row):
    # An unrelated native error or a later idle/done report cannot date a limit on screen.
    status = row.get('status') or {}
    ms = row.get('status_ms')
    if (status.get('state') == 'error' and (not status.get('msg') or native_refusal(status['msg']))
            and type(ms) is int and ms > 0):
        try:
            return datetime.fromtimestamp(ms / 1000, timezone.utc)
        except (OverflowError, OSError, ValueError):
            pass


def provider(spec):
    """The Pi provider of a spec, or None for agy, whose models share no API account."""
    harness, model = parse(spec)
    return model.partition('/')[0] if harness == 'pi' else None


def credit_error(reason):
    return isinstance(reason, str) and bool(CREDIT.search(reason))


def provider_models(spec):
    """Every known Pi model of the spec's provider: the factory's entries and what Pi lists."""
    name = provider(spec)
    if name is None:
        return [spec]
    known = {spec}
    try:
        rules = house()
        known.update([rules['builder'], rules['complex'], rules['complex_fallback'],
                      rules['step_from'], rules['step_to'], *rules['fallback']])
    except (OSError, ValueError):
        pass
    try:
        known.update(pi_catalog())
    except (OSError, subprocess.SubprocessError):
        pass
    return sorted(item for item in known if valid(item) and provider(item) == name)


@contextmanager
def edit_limits():
    STATE.mkdir(parents=True, exist_ok=True)
    # The mark and its reset must be decided under the same lock and replaced together.
    with (STATE/'limited.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        marks = limit_state()
        previous = marks.copy()
        yield marks, datetime.now(timezone.utc)
        if marks != previous:
            with tempfile.TemporaryDirectory(dir=STATE) as tmp:
                path = Path(tmp)/'limited.json'
                path.write_text(json.dumps(marks, indent=2) + '\n')
                path.replace(STATE/path.name)


def set_limit(marks, key, error, until, now):
    mark = dict(reason=error, until=until)
    if cutoff := cleared_at(marks.get(key, {}), now):
        mark['reset_at'] = cutoff.isoformat()
    marks[key] = mark


def update(model, error=None, *, until=None):
    """Apply an explicit limit hold or reset, not terminal error evidence."""
    key = canonical(model)
    wide = provider_models(key) if credit_error(error) else None
    with edit_limits() as (marks, now):
        if error is None:
            active = active_limits(marks, now)
            cleared = [key]
            if credit_error(active.get(key, {}).get('reason')) and provider(key):
                cleared += [name for name, mark in active.items() if name != key
                            and provider(name) == provider(key) and credit_error(mark.get('reason'))]
            for name in cleared:
                marks[name] = dict(until=now.isoformat(), reset_at=now.isoformat())
        else:
            reset = timestamp(until).isoformat() if until is not None else (None if wide else reset_time(error))
            for name in wide or [key]:
                set_limit(marks, name, error, reset, now)
        return active_limits(marks, now)


def check_refusal(model, observed_at, *, recover=False, attempted=False, state=None):
    marks, now = state if state is not None else (limit_state(), datetime.now(timezone.utc))
    disposition = refusal_disposition(marks.get(model, {}), observed_at, now)
    if attempted and disposition != 'cleared':
        raise ValueError('fallback already attempted; inspect terminal before retrying')
    if disposition == 'uncertain':
        raise ValueError(f'cannot date the limit error on {model} relative to its reset; inspect the build')
    if disposition == 'cleared' and not recover:
        raise ValueError(f'limit error on {model} predates its reset; inspect the build')
    return disposition


def record_refusal(model, error, observed_at, *, recover=False, attempted=False):
    key = canonical(model)
    wide = provider_models(key) if credit_error(error) else None
    with edit_limits() as (marks, now):
        disposition = check_refusal(key, observed_at, recover=recover, attempted=attempted, state=(marks, now))
        if disposition == 'mark':
            reset = None if wide else reset_time(error)
            for name in wide or [key]:
                if refusal_disposition(marks.get(name, {}), observed_at, now) == 'mark':
                    set_limit(marks, name, error, reset, now)
        return active_limits(marks, now), disposition == 'cleared'


def choose(ticket, listed, marks, current=None, *, harness=None, prefer=None):
    """The next listed unlimited fallback after current; prefer (a complex slice's fallback) comes first."""
    entries = order()
    current_key = canonical(current) if current and valid(current) else current
    if current_key in entries:
        index = entries.index(current_key) + 1
        entries = entries[index:] + entries[:index]
    candidates = []
    for entry in entries:
        if harness is not None and valid(entry) and parse(entry)[0] != harness:
            continue
        if not valid(entry) or entry not in listed:
            print(f'launch: skipping unlisted fallback {entry}', file=sys.stderr)
        elif entry != current_key and entry not in marks:
            candidates.append(entry)
    if prefer is not None and (harness is None or parse(prefer)[0] == harness):
        key = canonical(prefer)
        if key in listed and key != current_key and key not in marks:
            return key
        print(f'launch: complex-slice fallback {key} unavailable; using the fallback list', file=sys.stderr)
    if candidates:
        return candidates[0]
    question = shlex.join(['docket', 'question', 'new', '--ticket', ticket, '--kind', 'choice',
                           '--title', 'Build model limit', '--ask', 'No available fallback. How should we proceed?',
                           '--option', 'Wait for reset', '--option', 'Choose another model', '--recommend', 'Wait for reset'])
    hold = shlex.join(['docket', 'hold', ticket, '--reason', 'Waiting on model choice', '--waits-on', '<question-id>'])
    raise ValueError(f'no unlimited fallback; propose once: {question}; hold only {ticket}: {hold}')


# Pi renders the error above the editor, then the model in its status line.
# Never search scrollback, prompts, command echoes or the launch argv for a model.
FOOTER = re.compile(r'^(?:Current model: (\S+)|(?:.*\s{2,})?(?:\(([^() ]+)\) )?(\S+) • (?:off|minimal|low|medium|high|xhigh|max))$')
AGY_FOOTER = re.compile(r'^(?:Current model: agy:(\S+)|(?:.*\s{2,})?(?:auto|plan|accept-edits|manual)\s+·\s+(.+?)\s+·\s+(none|low|medium|high|xhigh|max))$', re.I)
# Anthropic's out-of-credit refusal: HTTP 400 invalid_request_error. Pi renders the SDK message as
# Error: 400 {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low ..."},...}
CREDIT = re.compile(r'credit balance is too low', re.I)
LIMIT = re.compile(r"credit balance is too low|(?:HTTP(?:/\d[.\d]*)? )?429\b|(?:rate[ _-]?limit(?:ed|_error)?|too many requests)\b|"
                   r"(?:you(?:'ve| have)? (?:hit|reached|exceeded) (?:your |the |a )?)?(?:extra[ -])?usage[ _-]limit\b|"
                   r"extra[ -]usage (?:is )?(?:disabled|exhausted|not enabled)|"
                   r"(?:individual )?quota (?:reached|exceeded)\b", re.I)


def screen(address, listed):
    view = subprocess.check_output(['hc', 'read', '--lines', '0', address], text=True, timeout=10)
    lines = [line.strip() for line in view.splitlines() if line.strip()]
    rules = [i for i, line in enumerate(lines) if line.startswith('────')]
    if rules:
        # The editor sits between the two rules. An unfinished draft is not idle.
        if len(rules) < 2 or rules[-2] != rules[-1] - 1:
            raise ValueError('cannot verify empty Pi editor')
        body, footer = lines[:rules[-2]], lines[rules[-1]+1:]
    else:
        # Compact displays put the current model last, above optional Bifrost status.
        end = -2 if lines and 'Bifrost ·' in lines[-1] else -1
        body, footer = lines[:end], lines[end:]
    match = FOOTER.fullmatch(footer[0]) if footer else None
    if not match:
        raise ValueError('cannot verify current Pi model; inspect terminal')
    explicit, provider, name = match.groups()
    model = explicit or (f'{provider}/{name}' if provider else name)
    if '/' not in model:
        names = [item for item in listed if '/' in item and item.partition('/')[2] == model]
        if len(names) != 1:
            raise ValueError('ambiguous current Pi model')
        model = names[0]
    if not re.fullmatch(MODEL, model):
        raise ValueError('invalid current Pi model')
    bifrost = []
    for line in footer:
        if 'Bifrost ·' in line:
            tokens = re.findall(r'(?:^|\s{2,})(Bifrost · (?:on|off|pinned|auto))(?=$|\s{2,})', line)
            if len(tokens) != 1:
                raise ValueError('ambiguous Bifrost status')
            bifrost.extend(tokens)
    if len(bifrost) > 1:
        raise ValueError('ambiguous Bifrost status')
    return model, bifrost, body


AGY_QUOTA = re.compile(r"\bindividual quota reached\b|\byou(?:'ve| have) reached your .{1,60}? quota limit\b", re.I)
AGY_QUOTA_OPTION = re.compile(
    r'^(?:[>❯›▸●•*-]\s*|\d+[.)]\s*)?(?:upgrade|buy top-?up credits|top-?up credits|add ai credits|switch model|not now'
    r'|wait until quota resets)(?:\b.*)?$|^keyboard:.*$',
    re.I,
)
# What agy prints after the quota line: upgrade pointers, the error id, menu headers and option blurbs.
AGY_QUOTA_TAIL = re.compile(
    r'https?://\S+|error id: \S+|(?:antigravity cli )?quota limit reached\b.*|higher rate limits\b.*|'
    r'purchase top-?up credits\b.*|continue with another available model\b.*', re.I)
AGY_EMPTY_EDITOR = re.compile(
    r'^[>❯›]\s*(?:(?:auto|plan|accept-edits|manual)\s+mode(?:\s*:.*)?|(?:ask|type|send|enter)\b.*)?$',
    re.I,
)


def agy_editor_empty(view):
    if not isinstance(view, str):
        return False
    lines = [line.strip() for line in view.splitlines() if line.strip()]
    rules = [i for i, line in enumerate(lines) if line.startswith('────')]
    if len(rules) < 2:
        return False
    editor = lines[rules[-2] + 1:rules[-1]]
    if not editor:
        return True
    return len(editor) == 1 and bool(AGY_EMPTY_EDITOR.fullmatch(editor[0]))


def agy_quota_menu(view):
    if not isinstance(view, str):
        return False
    lines = [line.strip() for line in view.splitlines() if line.strip()]
    if not lines:
        return False
    quota_at = [i for i, line in enumerate(lines) if AGY_QUOTA.search(line)]
    if quota_at:
        after = lines[quota_at[-1] + 1:]
        if any(AGY_QUOTA_OPTION.fullmatch(line) for line in after) or not agy_editor_empty(view):
            return True
    tail = lines[-10:]
    options = [line for line in tail if AGY_QUOTA_OPTION.fullmatch(line)]
    return len(options) >= 2 and any(re.search(r'(?i)\b(?:upgrade|top-?up credits)\b', line) for line in options)


def agy_screen(address, model_map):
    view = subprocess.check_output(['hc', 'read', '--lines', '0', address], text=True, timeout=10)
    lines = [line.strip() for line in view.splitlines() if line.strip()]
    if not lines:
        raise ValueError('cannot verify current agy model; inspect terminal')
    rules = [i for i, line in enumerate(lines) if line.startswith('────')]
    if len(rules) >= 2:
        editor = lines[rules[-2] + 1:rules[-1]]
        body = lines[:rules[-2]] + (editor if agy_quota_menu(view) and not agy_editor_empty(view) else [])
        footer = lines[rules[-1] + 1:]
    else:
        body, footer = lines[:-1], lines[-1:]
    match = AGY_FOOTER.fullmatch(footer[-1]) if footer else None
    if not match:
        raise ValueError('cannot verify current agy model; inspect terminal')
    explicit, display, effort = match.groups()
    if explicit:
        model = explicit
    else:
        wanted = f'{display} ({effort})'.lower()
        matches = [mid for mid, label in model_map.items() if label.lower() == wanted]
        if len(matches) != 1:
            raise ValueError(f'ambiguous current agy model: {display} ({effort})')
        model = matches[0]
    if not re.fullmatch(AGY_MODEL, model):
        raise ValueError('invalid current agy model')
    return f'agy:{model}', body


# Pi prints this hint below a provider error; it is not later output.
PI_HINT = re.compile(r'If this looks like a pi bug, use /bug\b.*', re.I)


# A provider error with a JSON body, as Pi shows Anthropic API errors; long ones wrap over several lines.
JSON_ERROR = re.compile(r'(?:Provider )?Error: \d{3} \{.*\}', re.I)
EXAMPLE = re.compile(r'(?i)\b(?:example|quote|sample|fixture)\b|```')


def wrapped_error(body, most=8):
    """Rejoin the screen's last lines into one JSON-body error when the wrap starts at its Error: line."""
    for start in range(len(body) - 2, max(len(body) - most, 0) - 1, -1):
        if re.match(r'(?:Provider )?Error: ', body[start], re.I):
            joined = ' '.join(body[start:])
            if JSON_ERROR.fullmatch(joined) and not (start and EXAMPLE.search(body[start - 1])):
                return joined
            return None
    return None


def native_refusal(native):
    """Return the limit error from hc's native error message, or None."""
    if isinstance(native, str) and LIMIT.search(native):
        return f'Error: {native.strip()}'


def refusal(body, native=None):
    """Return the limit error from hc's native error message, else from the screen's last line."""
    # Pi's own error text is not screen prose, and a wrapped screen error is split across lines.
    if error := native_refusal(native):
        return error
    if body and PI_HINT.fullmatch(body[-1]):
        body = body[:-1]
    while body and (AGY_QUOTA_OPTION.fullmatch(body[-1]) or AGY_QUOTA_TAIL.fullmatch(body[-1])):
        body = body[:-1]
    if len(body) >= 2 and AGY_QUOTA.search(body[-2]) and re.search(r'(?i)\bresets?\b', body[-1]):
        if not (len(body) > 2 and re.search(r'(?i)\b(?:example|quote|sample|fixture)\b|```', body[-3])):
            return f'{body[-2]} {body[-1]}'
    if body and not (len(body) > 1 and re.search(r'(?i)\b(?:example|quote|sample|fixture)\b|```', body[-2])):
        error = body[-1]
        match = re.fullmatch(r'(?:Provider )?Error: (.+)', error, re.I)
        if (match and LIMIT.search(match[1])) or AGY_QUOTA.search(error):
            return error
    error = wrapped_error(body)
    if error and LIMIT.search(error):
        return error
    raise ValueError('no current provider limit error; inspect terminal')


def startup_refusal(address, status=None):
    """Return a usage-limit refusal from startup status or visible screen, else None."""
    native = status.get('msg') if isinstance(status, dict) and status.get('state') == 'error' else None
    if error := native_refusal(native):
        return error
    try:
        view = subprocess.check_output(['hc', 'read', '--lines', '0', address], text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    lines = [line.strip() for line in view.splitlines() if line.strip()]
    if not lines:
        return None
    rules = [i for i, line in enumerate(lines) if line.startswith('────')]
    if len(rules) >= 2:
        editor = lines[rules[-2] + 1:rules[-1]]
        body = lines[:rules[-2]] + (editor if agy_quota_menu(view) and not agy_editor_empty(view) else [])
    else:
        body = list(lines)
        if body and 'Bifrost ·' in body[-1]:
            body.pop()
        if body and (FOOTER.fullmatch(body[-1]) or AGY_FOOTER.fullmatch(body[-1])):
            body.pop()
    try:
        return refusal(body, native)
    except ValueError:
        return None
