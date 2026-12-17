"""Read the catalog, docket and devserve configs on Python 3.9+."""
import json
import re

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None


# Only bare keys, one-line strings and decimal integers. Basic strings allow
# the escapes shared by JSON and TOML, not JSON's escaped slash or surrogates.
KEY = r'[A-Za-z0-9_-]+'
STRING = r"'[^']*'" + r'|"(?:[^"\\]|\\["\\bfnrt])*"'
ITEM = re.compile(rf'{STRING}|[+-]?(?:0|[1-9][0-9]{{0,18}})')
FIELD = re.compile(rf'({KEY})[ \t]*=[ \t]*({STRING})[ \t]*')


def scalar(token):
    if token.startswith("'"):
        return token[1:-1]
    if token.startswith('"'):
        return json.loads(token.replace('\t', r'\t'))
    return int(token)


def inline_env(rest, error):
    fields = {}
    rest = rest[1:].lstrip(' \t')
    if not rest.startswith('}'):
        while True:
            field = FIELD.match(rest)
            if not field or field[1] in fields:
                raise error
            fields[field[1]] = scalar(field[2])
            rest = rest[field.end():]
            if not rest.startswith(','):
                break
            rest = rest[1:].lstrip(' \t')
    if not rest.startswith('}'):
        raise error
    return fields, rest[1:]


def value(rest, lines, error):
    if rest.startswith('{'):
        return inline_env(rest, error)
    if not rest.startswith('['):
        if match := ITEM.match(rest):
            return scalar(match[0]), rest[match.end():]
        if match := re.match('true|false', rest):
            return match[0] == 'true', rest[match.end():]
        raise error

    items = []
    opening_error = error
    rest = rest[1:]
    need_comma = False
    while True:
        rest = rest.lstrip(' \t')
        if not rest or rest.startswith('#'):
            rest, error = next(lines, (None, opening_error))
            if rest is None:
                raise opening_error
        elif rest.startswith(']'):
            return items, rest[1:]
        elif need_comma and rest.startswith(','):
            need_comma = False
            rest = rest[1:]
        elif not need_comma and (item := ITEM.match(rest)):
            items.append(scalar(item[0]))
            rest = rest[item.end():]
            need_comma = True
        else:
            raise error


def checked_lines(text):
    for number, line in enumerate(text.replace('\r\n', '\n').split('\n'), 1):
        error = ValueError(f'invalid or unsupported TOML at line {number}')
        if re.search(r'[\x00-\x08\x0a-\x1f\x7f]', line):
            raise error
        yield line.lstrip(' \t'), error


def parse_subset(text):
    root = table = {}
    parents = set()
    rows = set()
    lines = checked_lines(text)
    for line, error in lines:
        if not line or line.startswith('#'):
            continue
        if match := re.match(rf'\[\[({KEY})\]\]', line):
            name = match[1]
            if name in root and name not in rows:
                raise error
            rows.add(name)
            table = {}
            root.setdefault(name, []).append(table)
            rest = line[match.end():]
        elif match := re.match(rf'\[(?:({KEY})\.)?({KEY})\]', line):
            parent, name = match.groups()
            container = root
            if parent:
                if parent in root and parent not in parents:
                    raise error
                parents.add(parent)
                container = root.setdefault(parent, {})
            if name in container:
                raise error
            container[name] = table = {}
            rest = line[match.end():]
        elif match := re.match(rf'({KEY})[ \t]*=[ \t]*', line):
            if match[1] in table:
                raise error
            table[match[1]], rest = value(line[match.end():], lines, error)
        else:
            raise error
        rest = rest.lstrip(' \t')
        if rest and not rest.startswith('#'):
            raise error
    return root


def loads(text):
    return tomllib.loads(text) if tomllib is not None else parse_subset(text)


def load(handle):
    return loads(handle.read().decode('utf-8'))
