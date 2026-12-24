"""Host-local usage limits, harness/model specs and evidence from visible screens."""
from datetime import datetime, timedelta, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile


STATE = Path(os.getenv('XDG_STATE_HOME') or Path.home()/'.local/state') / 'dispatch'
DEFAULT_ORDER = ['claude:claude-sonnet-5-6', 'openai-codex/gpt-6.3-astra']  # No paid model: moving to one needs the owner's answer.
MODEL = r'[\w.-]+/[\w./:+-]+'
AGY_MODEL = r'[\w][\w.-]*'
CLAUDE_MODEL = r'[\w][\w.-]*'
HARNESSES = ('pi', 'agy', 'claude')


def parse(spec):
    """Split a harness/model spec into (harness, model). Bare provider/model defaults to pi."""
    if not isinstance(spec, str):
        return 'pi', ''
    if spec.startswith('agy:'):
        return 'agy', spec[4:]
    if spec.startswith('claude:'):
        return 'claude', spec[7:]
    if spec.startswith('pi:'):
        return 'pi', spec[3:]
    return 'pi', spec


def format_spec(harness, model):
    if harness in ('agy', 'claude'):
        return f'{harness}:{model}'
    return model


def valid(spec):
    harness, model = parse(spec)
    if harness == 'agy':
        return bool(re.fullmatch(AGY_MODEL, model))
    if harness == 'claude':
        return bool(re.fullmatch(CLAUDE_MODEL, model))
    return bool(re.fullmatch(MODEL, model))


def canonical(spec):
    harness, model = parse(spec)
    if not valid(spec):
        raise ValueError('expected provider/model, agy:model or claude:model')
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
    return listed


def order():
    try:
        raw = (STATE/'fallback').read_text().splitlines()
    except FileNotFoundError:
        raw = DEFAULT_ORDER
    entries = []
    for line in raw:
        item = line.strip()
        if not item or item.startswith('#'):
            continue
        entries.append(canonical(item) if valid(item) else item)
    return list(dict.fromkeys(entries))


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


def limits():
    try:
        marks = json.loads((STATE/'limited.json').read_text())
    except FileNotFoundError:
        return {}
    if not isinstance(marks, dict):
        raise ValueError('invalid limited.json')
    now = datetime.now(timezone.utc)
    active = {}
    for name, mark in marks.items():
        if not isinstance(name, str) or not isinstance(mark, dict) or 'until' not in mark:
            raise ValueError('invalid limited.json')
        if mark['until'] is None or timestamp(mark['until']) > now:
            active[name] = mark
    return active


def update(model, error=None, *, until=None):
    key = canonical(model)
    STATE.mkdir(parents=True, exist_ok=True)
    # Coordinators in different repos share marks, not their checkout locks.
    with (STATE/'limited.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        marks = limits()
        if error is None:
            marks.pop(key, None)
        else:
            reset = timestamp(until).isoformat() if until is not None else reset_time(error)
            marks[key] = dict(reason=error, until=reset)
        with tempfile.TemporaryDirectory(dir=STATE) as tmp:
            path = Path(tmp)/'limited.json'
            path.write_text(json.dumps(marks, indent=2) + '\n')
            path.replace(STATE/path.name)
        return marks


def choose(ticket, listed, marks, current=None, *, harness=None):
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
    if candidates:
        return candidates[0]
    question = shlex.join(['docket', 'question', 'new', '--ticket', ticket, '--kind', 'choice',
                           '--title', 'Build model limit', '--ask', 'No available fallback. How should we proceed?',
                           '--option', 'Wait for reset', '--option', 'Choose another model', '--recommend', 'Wait for reset'])
    raise ValueError(f'no unlimited fallback; propose once: {question}')


# Pi renders the error above the editor, then the model in its status line.
# Never search scrollback, prompts, command echoes or the launch argv for a model.
FOOTER = re.compile(r'^(?:Current model: (\S+)|(?:.*\s{2,})?(?:\(([^() ]+)\) )?(\S+) • (?:off|minimal|low|medium|high|xhigh|max))$')
AGY_FOOTER = re.compile(r'^(?:Current model: agy:(\S+)|(?:.*\s{2,})?(?:auto|plan|accept-edits|manual)\s+·\s+(.+?)\s+·\s+(none|low|medium|high|xhigh|max))$', re.I)
LIMIT = re.compile(r"(?:HTTP(?:/\d[.\d]*)? )?429\b|(?:rate[ _-]?limit(?:ed|_error)?|too many requests)\b|"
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


def refusal(body, native=None):
    """Return the limit error from hc's native error message, else from the screen's last line."""
    # Pi's own error text is not screen prose, and a wrapped screen error is split across lines.
    if isinstance(native, str) and LIMIT.search(native):
        return f'Error: {native.strip()}'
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
    raise ValueError('no current provider limit error; inspect terminal')
