#!/usr/bin/env python3
"""House checks for the shared Open Factory Spec 0.2.0 factory (stdlib Python 3.9)."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FACTORY_KEYS = frozenset({
    "schemaVersion", "name", "description", "codeForges", "repositories",
    "secrets", "mcpServers", "hooks", "networkPolicy", "cloudProviders",
    "integrations", "extends", "workerDefaults", "agentDefaults",
    "scorerDefaults", "blueprint",
})
REPO_KEYS = frozenset({"owner", "name", "codeForge", "deferred"})
WORKER_DEFAULTS_KEYS = frozenset({"model", "harness", "runner", "secrets", "mcpServers", "hooks"})
BLUEPRINT_KEYS = frozenset({
    "extends", "params", "staffing", "workers", "gateOverrides",
    "worker", "start", "stages",
})
START_KEYS = frozenset({"to"})
STAGE_KEYS = frozenset({
    "displayName", "description", "worker", "extends", "params", "staffing",
    "workers", "gateOverrides", "inputs", "outputs", "prompt", "gates",
    "to", "start", "stages",
})
EDGE_KEYS = frozenset({"stage", "when"})
RESEARCH_EDGES = (("review", "close-out"), ("review", "prepare"))
RESEARCH_LABEL = "wayfinder:research"
GATE_KEYS = frozenset({"when", "prompt", "outputs"})
PROMPT_FILE_KEYS = frozenset({"file"})
WORKER_KEYS = frozenset({
    "extends", "params", "description", "workerRole", "spawnableBy",
    "model", "harness", "runner", "secrets", "mcpServers",
    "requiredRepos", "hooks", "networkPolicy",
})
HARNESS_KEYS = frozenset({"type", "model", "reasoningLevel", "auth"})
HARNESS_AUTH_KEYS = frozenset({"source", "secretName"})
RUNNER_REASONING = {
    'pi': frozenset({'off', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max'}),
    'agy': frozenset({'none', 'low', 'medium', 'high', 'xhigh', 'max'}),
    'claude': frozenset({'low', 'medium', 'high', 'xhigh', 'max'}),
    # Levels every Codex catalog model supports (`codex debug models`); ultra and persistent are model-specific.
    'codex': frozenset({'low', 'medium', 'high', 'xhigh', 'max'}),
}
WORKER_NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
WORKER_ROLES = frozenset({"foreman", "triage", "spec", "implement", "review", "verify", "custom", None})
RESERVED_STAGES = frozenset({"start", "end", "foreman"})
# docs/specs/factory-runner.md decision 13: each docket owner approval kind is consumed by exactly one gate.
APPROVAL_KINDS = ("go", "design", "pull-approve")
SCORE_SOURCES = frozenset({"first_publish_no_fix", "recorded_fix_rounds",
                           "build_to_publish_minutes", "model_change_lines"})

# A tracked repo's factory file: an OFS 0.2.0 import file (schemas/import.schema.json) at
# REPO_FILE in the repo's main checkout, selecting the shared factory, plus x-house differences.
# docs/specs/factory.md, decision 2's resolution.
REPO_FILE = os.path.join(".factory", "imports", "house.yaml")
SHARED_SOURCE = ("rpmessner", "skills")
SHARED_PATH = "factory"
IMPORT_SELECTORS = frozenset({
    "blueprints", "workers", "settings", "runners", "automations", "scorers", "routers", "skills",
})
IMPORT_KEYS = frozenset({"source", "path", "bundles"}) | IMPORT_SELECTORS
IMPORT_SOURCE_KEYS = frozenset({"owner", "repo", "codeForge", "ref"})
SELECTOR_KEYS = frozenset({"include", "exclude"})
HOUSE_REPO_FILE_KEYS = frozenset({"repo", "differences"})
HOUSE_REPO_KEYS = frozenset({"owner", "name"})
DIFFERENCE_KEYS = frozenset({"stage", "note"})
SOURCE_SHORTHAND_RE = re.compile(r"^\s*([^\s:@/]+\s*:\s*)?[^@/:\s][^@:]*/[^@/:]+(@[^@]+)?$")


def _check_unknown_keys(mapping, allowed, label, errors):
    for key in mapping:
        if key not in allowed and not (isinstance(key, str) and key.startswith("x-")):
            errors.append(f"factory: {label}: unknown key '{key}' (extensions must use 'x-' prefix)")


class YamlError(ValueError):
    """Raised when YAML or frontmatter syntax is invalid."""


def _strip_comment(line):
    in_single = False
    in_double = False
    escaped = False
    for i, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if i == 0 or line[i - 1] in (" ", "\t"):
                return line[:i].rstrip()
    return line.rstrip()


def _parse_scalar(text, lineno):
    s = text.strip()
    if s == "{}":
        return {}
    if s == "[]":
        return []
    if s == "":
        return ""
    if s.startswith('"'):
        if len(s) < 2 or not s.endswith('"'):
            raise YamlError(f"line {lineno}: unterminated double-quoted string")
        out = []
        i = 1
        end = len(s) - 1
        escapes = {'"': '"', "\\": "\\", "n": "\n", "t": "\t", "r": "\r"}
        while i < end:
            ch = s[i]
            if ch == "\\":
                i += 1
                if i >= end or s[i] not in escapes:
                    raise YamlError(f"line {lineno}: unsupported escape sequence")
                out.append(escapes[s[i]])
            else:
                out.append(ch)
            i += 1
        return "".join(out)
    if s.startswith("'"):
        if len(s) < 2 or not s.endswith("'"):
            raise YamlError(f"line {lineno}: unterminated single-quoted string")
        return s[1:-1].replace("''", "'")
    if s in ("null", "~"):
        return None
    if s == "true":
        return True
    if s == "false":
        return False
    if re.fullmatch(r"-?(?:0|[1-9][0-9]*)", s):
        return int(s)
    return s


def _split_mapping_line(content, lineno):
    in_single = False
    in_double = False
    escaped = False
    for i, ch in enumerate(content):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ":" and not in_single and not in_double:
            if i + 1 == len(content) or content[i + 1] in (" ", "\t"):
                key = content[:i].strip()
                if not key:
                    raise YamlError(f"line {lineno}: empty mapping key")
                if key[0] in ("'", '"'):
                    key = _parse_scalar(key, lineno)
                rest = content[i + 1 :].strip()
                return key, rest
    return None, None


def _tokenize_yaml(text):
    tokens = []
    for lineno, raw in enumerate(text.replace("\r\n", "\n").replace("\r", "\n").splitlines(), 1):
        stripped = _strip_comment(raw)
        if not stripped.strip():
            continue
        indent = len(stripped) - len(stripped.lstrip(" "))
        if "\t" in stripped[:indent]:
            raise YamlError(f"line {lineno}: tab indentation is not allowed")
        tokens.append((indent, stripped[indent:], lineno))
    return tokens


def _parse_block(tokens, idx, indent):
    if idx >= len(tokens):
        return {}, idx
    cur_indent, content, _ = tokens[idx]
    if cur_indent < indent:
        return {}, idx
    if content == "-" or content.startswith("- "):
        return _parse_sequence(tokens, idx, cur_indent)
    return _parse_mapping(tokens, idx, cur_indent)


def _parse_sequence(tokens, idx, indent):
    items = []
    while idx < len(tokens):
        cur_indent, content, lineno = tokens[idx]
        if cur_indent < indent:
            break
        if cur_indent > indent:
            raise YamlError(f"line {lineno}: unexpected indentation in sequence")
        if content != "-" and not content.startswith("- "):
            break
        rest = content[1:].lstrip(" ")
        item_indent = cur_indent + len(content) - len(rest)
        idx += 1
        if not rest:
            if idx < len(tokens) and tokens[idx][0] > cur_indent:
                val, idx = _parse_block(tokens, idx, tokens[idx][0])
                items.append(val)
            else:
                items.append(None)
            continue
        key, val_rest = _split_mapping_line(rest, lineno)
        if key is not None:
            entry = {}
            if val_rest:
                entry[key] = _parse_scalar(val_rest, lineno)
            elif idx < len(tokens) and tokens[idx][0] > item_indent:
                entry[key], idx = _parse_block(tokens, idx, tokens[idx][0])
            else:
                entry[key] = None
            if idx < len(tokens) and tokens[idx][0] == item_indent:
                more, idx = _parse_mapping(tokens, idx, item_indent, existing=entry)
                entry = more
            items.append(entry)
        else:
            items.append(_parse_scalar(rest, lineno))
    return items, idx


def _parse_mapping(tokens, idx, indent, existing=None):
    mapping = {} if existing is None else existing
    while idx < len(tokens):
        cur_indent, content, lineno = tokens[idx]
        if cur_indent < indent:
            break
        if cur_indent > indent:
            raise YamlError(f"line {lineno}: unexpected indentation in mapping")
        if content == "-" or content.startswith("- "):
            break
        key, rest = _split_mapping_line(content, lineno)
        if key is None:
            raise YamlError(f"line {lineno}: expected mapping entry")
        if key in mapping:
            raise YamlError(f"line {lineno}: duplicate key '{key}'")
        idx += 1
        if rest:
            mapping[key] = _parse_scalar(rest, lineno)
        elif idx < len(tokens) and tokens[idx][0] > indent:
            mapping[key], idx = _parse_block(tokens, idx, tokens[idx][0])
        elif idx < len(tokens) and tokens[idx][0] == indent and (
            tokens[idx][1] == "-" or tokens[idx][1].startswith("- ")
        ):
            mapping[key], idx = _parse_sequence(tokens, idx, indent)
        else:
            mapping[key] = None
    return mapping, idx


def parse_yaml_mapping(text):
    tokens = _tokenize_yaml(text)
    if not tokens:
        return {}
    data, idx = _parse_block(tokens, 0, tokens[0][0])
    if idx != len(tokens):
        raise YamlError(f"line {tokens[idx][2]}: trailing content")
    if not isinstance(data, dict):
        raise YamlError("top-level YAML document must be a mapping")
    return data


def parse_frontmatter(text):
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.splitlines()
    if not lines or lines[0] != "---":
        raise YamlError("missing opening '---' frontmatter fence")
    close = None
    for i in range(1, len(lines)):
        if lines[i] == "---":
            close = i
            break
    if close is None:
        raise YamlError("missing closing '---' frontmatter fence")
    fm_text = "\n".join(lines[1:close])
    return parse_yaml_mapping(fm_text)


def load_workers(factory_dir, errors):
    workers = {}
    workers_dir = os.path.join(factory_dir, "workers")
    if not os.path.isdir(workers_dir):
        errors.append("factory: missing workers/ directory")
        return workers
    for name in sorted(os.listdir(workers_dir)):
        wdir = os.path.join(workers_dir, name)
        if not os.path.isdir(wdir):
            continue
        wfile = os.path.join(wdir, "worker.md")
        if not os.path.isfile(wfile):
            errors.append(f"factory: workers/{name}: missing worker.md")
            continue
        try:
            with open(wfile, encoding="utf-8") as handle:
                fm = parse_frontmatter(handle.read())
        except YamlError as exc:
            errors.append(f"factory: workers/{name}/worker.md: {exc}")
            continue
        workers[name] = fm
    return workers


def _check_harness(harness, label, errors, require_type_and_model=False):
    if not isinstance(harness, dict):
        errors.append(f"factory: {label}: harness must be a mapping")
        return
    _check_unknown_keys(harness, HARNESS_KEYS, label, errors)
    if require_type_and_model:
        if not isinstance(harness.get("type"), str) or not harness["type"].strip():
            errors.append(f"factory: {label}: harness.type is required")
        if not isinstance(harness.get("model"), str):
            errors.append(f"factory: {label}: harness.model is required")
    elif not any(k in harness for k in ("type", "model", "reasoningLevel", "auth")):
        errors.append(f"factory: {label}: harness must declare at least one of type, model, reasoningLevel, or auth")
    auth = harness.get("auth")
    if isinstance(auth, dict):
        _check_unknown_keys(auth, HARNESS_AUTH_KEYS, f"{label}.auth", errors)


def _check_manifest_structure(manifest, errors):
    _check_unknown_keys(manifest, FACTORY_KEYS, "factory.yaml", errors)
    if manifest.get("schemaVersion") != "0.2.0":
        errors.append(f"factory: factory.yaml: schemaVersion must be '0.2.0', got {manifest.get('schemaVersion')!r}")
    name = manifest.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append("factory: factory.yaml: 'name' must be a non-empty string")
    repos = manifest.get("repositories")
    if not isinstance(repos, list):
        errors.append("factory: factory.yaml: 'repositories' must be a list")
    else:
        for idx, repo in enumerate(repos):
            if not isinstance(repo, dict):
                errors.append(f"factory: factory.yaml: repositories[{idx}] must be a mapping")
                continue
            _check_unknown_keys(repo, REPO_KEYS, f"repositories[{idx}]", errors)
            for field in ("owner", "name"):
                val = repo.get(field)
                if not isinstance(val, str) or not val.strip():
                    errors.append(f"factory: factory.yaml: repositories[{idx}].{field} is required")

    has_wd = "workerDefaults" in manifest
    has_ad = "agentDefaults" in manifest
    has_ext = "extends" in manifest
    if not (has_wd or has_ad or has_ext):
        errors.append("factory: factory.yaml: must declare one of workerDefaults, agentDefaults, or extends")
    if has_wd and has_ad:
        errors.append("factory: factory.yaml: workerDefaults and agentDefaults are mutually exclusive")
    for defaults_key in ("workerDefaults", "agentDefaults"):
        if defaults_key in manifest:
            defaults = manifest[defaults_key]
            if not isinstance(defaults, dict):
                errors.append(f"factory: factory.yaml: {defaults_key} must be a mapping")
            else:
                _check_unknown_keys(defaults, WORKER_DEFAULTS_KEYS, defaults_key, errors)
                if "model" in defaults and "harness" in defaults:
                    errors.append(f"factory: factory.yaml: {defaults_key} cannot declare both model and harness")
                if "harness" in defaults:
                    _check_harness(defaults["harness"], f"{defaults_key}.harness", errors, require_type_and_model=True)


def _extract_edges(to_value, label, errors):
    targets = []
    if isinstance(to_value, str):
        if not to_value.strip():
            errors.append(f"factory: {label}: empty transition target")
        else:
            targets.append(to_value)
    elif isinstance(to_value, list):
        if not to_value:
            errors.append(f"factory: {label}: transition list must not be empty")
        for idx, edge in enumerate(to_value):
            if not isinstance(edge, dict):
                errors.append(f"factory: {label}[{idx}]: transition must be a mapping")
                continue
            _check_unknown_keys(edge, EDGE_KEYS, f"{label}[{idx}]", errors)
            target = edge.get("stage")
            when = edge.get("when")
            if not isinstance(target, str) or not target.strip():
                errors.append(f"factory: {label}[{idx}]: missing 'stage'")
            else:
                targets.append(target)
            if not isinstance(when, str) or not when.strip():
                errors.append(f"factory: {label}[{idx}]: missing 'when'")
    else:
        errors.append(f"factory: {label}: missing or invalid 'to'")
    return targets


def _check_blueprint_graph(blueprint, errors):
    _check_unknown_keys(blueprint, BLUEPRINT_KEYS, "blueprint", errors)
    start = blueprint.get("start")
    stages = blueprint.get("stages")
    if not isinstance(start, dict):
        errors.append("factory: blueprint.start must be a mapping")
        return 0, set()
    _check_unknown_keys(start, START_KEYS, "blueprint.start", errors)
    if not isinstance(stages, dict) or not stages:
        errors.append("factory: blueprint.stages must be a non-empty mapping")
        return 0, set()

    stage_names = list(stages.keys())
    stage_set = set(stage_names)
    for name in stage_names:
        if not isinstance(name, str) or not name.strip() or "/" in name or name in RESERVED_STAGES:
            errors.append(f"factory: invalid stage name '{name}'")

    start_targets = _extract_edges(start.get("to"), "blueprint.start.to", errors)
    for target in start_targets:
        if target == "end":
            errors.append("factory: blueprint.start.to cannot target 'end'")
        elif target not in stage_set:
            errors.append(f"factory: blueprint.start.to references unknown stage '{target}'")

    adjacency = {}
    for name, stage in stages.items():
        if not isinstance(stage, dict):
            errors.append(f"factory: stage '{name}' must be a mapping")
            adjacency[name] = []
            continue
        _check_unknown_keys(stage, STAGE_KEYS, f"stage '{name}'", errors)
        prompt = stage.get("prompt")
        if isinstance(prompt, dict):
            _check_unknown_keys(prompt, PROMPT_FILE_KEYS, f"stage '{name}'.prompt", errors)
        elif prompt is None and "start" not in stage and "extends" not in stage:
            errors.append(f"factory: stage '{name}': missing 'prompt'")
        gates = stage.get("gates")
        if gates is not None:
            if not isinstance(gates, dict) or not gates:
                errors.append(f"factory: stage '{name}'.gates must be a non-empty mapping")
            else:
                for gname, gate in gates.items():
                    if not isinstance(gate, dict):
                        errors.append(f"factory: stage '{name}'.gates.{gname} must be a mapping")
                        continue
                    _check_unknown_keys(gate, GATE_KEYS, f"stage '{name}'.gates.{gname}", errors)
                    for req in ("prompt", "outputs"):
                        val = gate.get(req)
                        if not isinstance(val, str) or not val.strip():
                            errors.append(f"factory: stage '{name}'.gates.{gname}: missing '{req}'")
        to = stage.get("to")
        targets = _extract_edges(to, f"stage '{name}'.to", errors)
        for frm, target in RESEARCH_EDGES:
            if name == frm and target in targets:
                conditions = [edge.get("x-house") for edge in to
                              if isinstance(edge, dict) and edge.get("stage") == target]
                if conditions != [{"ticketLabel": RESEARCH_LABEL}]:
                    errors.append(f"factory: edge '{frm}' -> '{target}' requires x-house.ticketLabel: {RESEARCH_LABEL}")
        valid_targets = []
        for target in targets:
            if target != "end" and target not in stage_set:
                errors.append(f"factory: stage '{name}' references unknown target stage '{target}'")
            else:
                valid_targets.append(target)
        adjacency[name] = valid_targets

    reachable = set()
    queue = [t for t in start_targets if t in stage_set]
    while queue:
        cur = queue.pop(0)
        if cur in reachable:
            continue
        reachable.add(cur)
        for nxt in adjacency.get(cur, ()):
            if nxt in stage_set and nxt not in reachable:
                queue.append(nxt)

    for name in stage_names:
        if name not in reachable:
            errors.append(f"factory: stage '{name}' is unreachable from start")

    can_end = _stages_reaching_end(stage_names, adjacency)
    for name in stage_names:
        if name not in can_end:
            errors.append(f"factory: stage '{name}' cannot reach 'end'")

    edges = {("start", target) for target in start_targets if target in stage_set}
    edges.update((stage, target) for stage, targets in adjacency.items() for target in targets)
    return len(stage_names), edges


def _stages_reaching_end(stage_names, adjacency):
    can_end = set()
    changed = True
    while changed:
        changed = False
        for name in stage_names:
            if name in can_end:
                continue
            if any(t == "end" or t in can_end for t in adjacency.get(name, ())):
                can_end.add(name)
                changed = True
    return can_end


def _check_approval_kinds(blueprint, errors):
    """Every gate names one approval kind (x-approval), and each kind is named by exactly one gate."""
    stages = blueprint.get("stages")
    if not isinstance(stages, dict):
        return
    by_kind = {kind: [] for kind in APPROVAL_KINDS}
    pending = list(stages.items())
    while pending:
        path, stage = pending.pop()
        if not isinstance(stage, dict):
            continue
        nested = stage.get("stages")
        if isinstance(nested, dict):
            pending.extend((f"{path}.stages.{name}", child) for name, child in nested.items())
        gates = stage.get("gates")
        if not isinstance(gates, dict):
            continue
        for name, gate in gates.items():
            label = f"{path}.gates.{name}"
            kind = gate.get("x-approval") if isinstance(gate, dict) else None
            if kind is None:
                errors.append(f"factory: gate '{label}' has no x-approval kind (one of {', '.join(APPROVAL_KINDS)})")
            elif kind not in APPROVAL_KINDS:
                errors.append(f"factory: gate '{label}': unknown approval kind {kind!r} (one of {', '.join(APPROVAL_KINDS)})")
            else:
                by_kind[kind].append(label)
    for kind in APPROVAL_KINDS:
        found = by_kind[kind]
        if len(found) != 1:
            errors.append(
                f"factory: approval kind '{kind}' must map to exactly one gate, found {len(found)}"
                + (f" ({', '.join(found)})" if found else "")
            )


def _check_workers_and_refs(factory_dir, blueprint, workers, errors):
    if not workers:
        errors.append("factory: at least one worker is required under workers/")
        return

    for name, fm in workers.items():
        label = f"workers/{name}/worker.md"
        _check_unknown_keys(fm, WORKER_KEYS, label, errors)
        if "workerRole" in fm and fm["workerRole"] not in WORKER_ROLES:
            errors.append(f"factory: {label}: invalid workerRole {fm['workerRole']!r}")
        if "model" in fm and "harness" in fm:
            errors.append(f"factory: {label}: cannot declare both model and harness")
        if "harness" in fm:
            _check_harness(fm["harness"], f"{label}.harness", errors)
        if "spawnableBy" in fm:
            errors.append(f"factory: {label}: 'spawnableBy' is disallowed when factory declares a blueprint")

    foremen = [name for name, fm in workers.items() if fm.get("workerRole") == "foreman"]
    if len(foremen) != 1:
        errors.append(
            f"factory: expected exactly 1 foreman worker, found {len(foremen)}"
            + (f" ({', '.join(foremen)})" if foremen else "")
        )

    root_worker = blueprint.get("worker")
    if not isinstance(root_worker, str) or not root_worker.strip():
        errors.append("factory: blueprint.worker is required")
    elif root_worker not in workers:
        errors.append(f"factory: blueprint.worker references missing worker '{root_worker}'")
    elif len(foremen) == 1 and root_worker != foremen[0]:
        errors.append(f"factory: blueprint.worker '{root_worker}' must be the foreman worker '{foremen[0]}'")

    stages = blueprint.get("stages")
    if not isinstance(stages, dict):
        return
    factory_root = os.path.realpath(factory_dir)
    for name, stage in stages.items():
        if not isinstance(stage, dict):
            continue
        wname = stage.get("worker")
        if not isinstance(wname, str) or not wname.strip():
            errors.append(f"factory: stage '{name}': missing 'worker'")
        elif wname not in workers:
            errors.append(f"factory: stage '{name}' references missing worker '{wname}'")
        prompt = stage.get("prompt")
        if isinstance(prompt, dict) and isinstance(prompt.get("file"), str):
            rel = prompt["file"]
            target = os.path.realpath(os.path.join(factory_root, rel))
            if not (target.startswith(factory_root + os.sep) and os.path.isfile(target)):
                errors.append(f"factory: stage '{name}': prompt file '{rel}' does not exist inside factory root")


MERGE_TYPE_KEYS = frozenset({"owner_approve", "review", "gate"})
MERGE_GATES = frozenset({"full", "builds-and-tests"})
MERGE_TYPES_KEYS = frozenset({"types", "protectedPaths"})
# Always production, whatever the type (docs/specs/merge-types.md, decision 6).
REQUIRED_PROTECTED_PATHS = ("agents/claude-hooks/", "pi/house-guard/", "factory/", ".factory/")


def _check_merge_types(manifest, errors):
    """x-house.merge-types: the named merge rules and the always-protected paths. Checked whenever
    the manifest carries x-house, so the house factory cannot lose the table."""
    house = manifest.get("x-house")
    if house is None:
        return
    label = "factory: factory.yaml: x-house.merge-types"
    table = house.get("merge-types") if isinstance(house, dict) else None
    if not isinstance(table, dict):
        errors.append(f"{label} mapping is required (types and protectedPaths)")
        return
    _check_unknown_keys(table, MERGE_TYPES_KEYS, "x-house.merge-types", errors)
    types = table.get("types")
    if not isinstance(types, dict) or not types:
        errors.append(f"{label}.types must be a mapping of type name to rule")
    else:
        if "production" not in types:
            errors.append(f"{label}.types: production is required (a project with no type is production)")
        for name, rule in types.items():
            where = f"{label}.types.{name}"
            if not isinstance(rule, dict):
                errors.append(f"{where} must be a mapping")
                continue
            _check_unknown_keys(rule, MERGE_TYPE_KEYS, f"x-house.merge-types.types.{name}", errors)
            for field in ("owner_approve", "review"):
                if not isinstance(rule.get(field), bool):
                    errors.append(f"{where}.{field} is required and must be true or false")
            if rule.get("gate") not in MERGE_GATES:
                errors.append(f"{where}.gate is required: one of {', '.join(sorted(MERGE_GATES))}")
        production = types.get("production")
        if isinstance(production, dict) and production.get("owner_approve") is not True:
            errors.append(f"{label}.types.production.owner_approve must be true")
    paths = table.get("protectedPaths")
    if not isinstance(paths, list) or not all(isinstance(p, str) and p.strip() for p in paths):
        errors.append(f"{label}.protectedPaths must be a list of paths")
        return
    for required in REQUIRED_PROTECTED_PATHS:
        if required not in paths:
            errors.append(f"{label}.protectedPaths must include {required}")


RUNNER_LABEL = "factory: factory.yaml: x-runner"
RUNNER_INTERRUPTS = {"asked": "return_to", "held": "return_to"}
RUNNER_SPECIAL_STATES = {"*", "target", "return_to", *RUNNER_INTERRUPTS}
RUNNER_SOURCES = ("runner", "agent", "owner", "world")


def _runner_names(value, label, errors):
    if not isinstance(value, list) or not all(_nonempty(name) for name in value):
        errors.append(f"{label} must be a list of names")
        return []
    return value


def _runner_row_edges(row, sources, target, owners, abandon, label, errors):
    """Project a row onto the stage graph; stage-preserving rows contribute no edges."""
    via = row.get("via")
    reenter = row.get("reenter", False)
    if via is not None and (not _nonempty(via) or reenter or
                            len(sources) != 1 or owners.get(sources[0]) != "start" or target not in owners):
        errors.append(f"{label}: via is only for a path from the initial state through the start stage")
        return set()
    if reenter and (target not in owners or any(owners.get(state) != owners[target] for state in sources)):
        errors.append(f"{label}: reenter requires a concrete stage self-edge")
        return set()
    if target in {"return_to", "target"}:
        if target == "return_to" and all(state in RUNNER_INTERRUPTS for state in sources):
            return set()
        errors.append(f"{label}: invalid dynamic target '{target}'")
        return set()
    if target in RUNNER_INTERRUPTS:
        if any(owners.get(state) in {"start", "end"} for state in sources):
            errors.append(f"{label}: cannot interrupt a start or end state")
        return set()

    moves = set()
    for state in sources:
        source_stage, target_stage = owners.get(state), owners[target]
        if (row.get("event") == "abandoned" and row.get("source") == "owner" and target == "abandoned"
                and isinstance(abandon, dict) and abandon.get("to") == target_stage == "end"
                and (abandon.get("from") == "*" or (source_stage and abandon.get("from") == source_stage))
                and source_stage not in {"start", "end"}):
            continue  # The house abandon route is not a blueprint edge and cannot cover one.
        if source_stage is None:
            errors.append(f"{label}: interrupt '{state}' must leave via return_to")
        elif via is not None:
            moves.update(((source_stage, via), (via, target_stage)))
        elif source_stage != target_stage or reenter:
            moves.add((source_stage, target_stage))
    return moves


def _check_runner(manifest, blueprint, edges, errors):
    if "x-runner" not in manifest:
        return
    runner = manifest["x-runner"]
    if not isinstance(runner, dict):
        errors.append(f"{RUNNER_LABEL} must be a mapping")
        return
    _check_unknown_keys(runner, {"initial", "stages", "end_states", "interrupts", "rows"}, "x-runner", errors)
    stages = blueprint.get("stages")
    stage_states = runner.get("stages")
    initial = runner.get("initial")
    if not isinstance(stages, dict):
        return  # Reported by the blueprint graph check.
    if not isinstance(stage_states, dict):
        errors.append(f"{RUNNER_LABEL}.stages must map blueprint stages to lists of states")
        return
    if not _nonempty(initial):
        errors.append(f"{RUNNER_LABEL}.initial must name the state before start")
        return
    end_states = _runner_names(runner.get("end_states"), f"{RUNNER_LABEL}.end_states", errors)
    for state in [initial, *end_states]:
        if state in RUNNER_SPECIAL_STATES:
            errors.append(f"{RUNNER_LABEL}: reserved runner state '{state}' cannot be initial or an end state")
    if initial in end_states:
        errors.append(f"{RUNNER_LABEL}: initial state '{initial}' cannot also be an end state")
    if runner.get("interrupts") != RUNNER_INTERRUPTS:
        errors.append(f"{RUNNER_LABEL}.interrupts must declare asked and held with return_to data")
    owners = {initial: "start", **dict.fromkeys(end_states, "end")}
    for stage, states in stage_states.items():
        if stage not in stages:
            errors.append(f"{RUNNER_LABEL}.stages: unknown blueprint stage '{stage}'")
            continue
        for state in _runner_names(states, f"{RUNNER_LABEL}.stages.{stage}", errors):
            if state in RUNNER_INTERRUPTS:
                errors.append(f"{RUNNER_LABEL}: interrupt '{state}' cannot belong to stage '{stage}'")
            elif state in RUNNER_SPECIAL_STATES:
                errors.append(f"{RUNNER_LABEL}: reserved runner state '{state}' cannot belong to stage '{stage}'")
            elif state in owners:
                errors.append(f"{RUNNER_LABEL}: state '{state}' is held by both '{owners[state]}' and '{stage}'")
            else:
                owners[state] = stage

    rows = runner.get("rows")
    if not isinstance(rows, list) or not rows:
        errors.append(f"{RUNNER_LABEL}.rows must be a non-empty list")
        return
    house = manifest.get("x-house")
    abandon = house.get("abandon") if isinstance(house, dict) else None
    active = [state for state, stage in owners.items() if stage not in {"start", "end"}]
    active.extend(RUNNER_INTERRUPTS)
    covered = set()
    for index, row in enumerate(rows, 1):
        label = f"{RUNNER_LABEL} row {index}"
        if not isinstance(row, dict):
            errors.append(f"{label} must be a mapping")
            continue
        event = row.get("event")
        label += f" ({event})"
        start_errors = len(errors)
        _check_unknown_keys(row, {"from", "event", "source", "guard", "to", "effects", "via", "reenter"},
                            f"x-runner row {index}", errors)
        events = _runner_names([event] if isinstance(event, str) else event, f"{label}.event", errors)
        if not events:
            errors.append(f"{label}: event must name at least one event")
        source = row.get("source")
        if source not in RUNNER_SOURCES:
            errors.append(f"{label}: source must be one of {', '.join(RUNNER_SOURCES)}")
        guard = row.get("guard", [])
        guards = _runner_names([guard] if isinstance(guard, str) else guard, f"{label}.guard", errors)
        if source == "runner" and "clear" not in guards:
            errors.append(f"{label}: runner events require the 'clear' guard")
        effects = _runner_names(row.get("effects"), f"{label}.effects", errors)
        if not isinstance(row.get("reenter", False), bool):
            errors.append(f"{label}: reenter must be true or false")
        sources = row.get("from")
        if sources == "*":
            sources = active
        elif not isinstance(sources, list):
            sources = [sources]
        if not sources:
            errors.append(f"{label}: from must name at least one state")
        target = row.get("to")
        if "recovery_resume" in events and target != "return_to":
            errors.append(f"{label}: destination must be 'return_to'")
        for state in [*sources, target]:
            if not _nonempty(state):
                errors.append(f"{label}: from and to must name states")
            elif state not in owners and state not in RUNNER_INTERRUPTS and state not in {"target", "return_to"}:
                errors.append(f"{label}: state '{state}' has no stage")
        if any(state in ("target", "return_to") for state in sources):
            errors.append(f"{label}: from cannot use a dynamic target name")
        if len(errors) != start_errors:
            continue
        if target == "writing_pr" and "start_pr_writer" not in effects:
            errors.append(f"{label}: entering 'writing_pr' requires 'start_pr_writer'")
        moves = _runner_row_edges(row, sources, target, owners, abandon, label, errors)
        for source_stage, target_stage in sorted(moves - edges):
            errors.append(f"{label}: no blueprint edge '{source_stage}' -> '{target_stage}'")
        covered.update(moves)
    for source_stage, target_stage in sorted(edges - covered):
        errors.append(f"{RUNNER_LABEL}: blueprint edge '{source_stage}' -> '{target_stage}' has no runner row")




def runner_worker_names(manifest):
    house = manifest.get('x-house')
    names = house.get('runnerWorkers', []) if isinstance(house, dict) else []
    if (not isinstance(names, list)
            or not all(isinstance(name, str) and WORKER_NAME.fullmatch(name) for name in names)
            or len(set(names)) != len(names)):
        raise ValueError('x-house.runnerWorkers must be a list of unique worker names')
    if {'builder', 'coordinator'}.intersection(names):
        raise ValueError('x-house.runnerWorkers must not include builder or coordinator')
    return names


def _check_runner_workers(manifest, workers, errors):
    try:
        names = runner_worker_names(manifest)
    except ValueError as exc:
        errors.append(f'factory: factory.yaml: {exc}')
        return
    for name in names:
        label = f'factory: workers/{name}/worker.md'
        if name not in workers:
            errors.append(f'{label}: missing runner worker')
            continue
        errors.extend(check_runner_worker(name, workers[name]))


def check_runner_worker(name, fm):
    label = f'factory: workers/{name}/worker.md'
    errors = []
    harness = fm.get('harness')
    if harness is None:
        errors.append(f'{label}: harness is required')
    elif not isinstance(harness, dict):
        errors.append(f'{label}: harness must be a mapping')
    else:
        for field in ('type', 'model', 'reasoningLevel'):
            if not _nonempty(harness.get(field)):
                errors.append(f'{label}: harness.{field} is required')
        kind = harness.get('type')
        effort = harness.get('reasoningLevel')
        if _nonempty(kind) and kind not in RUNNER_REASONING:
            errors.append(f'{label}: unsupported runner harness {kind!r}')
        elif _nonempty(kind) and _nonempty(effort) and effort not in RUNNER_REASONING[kind]:
            errors.append(f'{label}: unsupported reasoning level {effort!r} for {kind}')
    house = fm.get('x-house')
    timeout = house.get('timeoutSeconds') if isinstance(house, dict) else None
    if type(timeout) is not int or timeout < 1:
        errors.append(f'{label}: x-house.timeoutSeconds must be a positive integer')
    return errors


def inspect_factory(factory_dir):
    errors = []
    manifest_path = os.path.join(factory_dir, "factory.yaml")
    if not os.path.isfile(manifest_path):
        errors.append(f"factory: missing {manifest_path}")
        return errors, 0, 0
    try:
        with open(manifest_path, encoding="utf-8") as handle:
            manifest = parse_yaml_mapping(handle.read())
    except YamlError as exc:
        errors.append(f"factory: factory.yaml: {exc}")
        return errors, 0, 0

    _check_manifest_structure(manifest, errors)
    _check_merge_types(manifest, errors)
    workers = load_workers(factory_dir, errors)
    _check_runner_workers(manifest, workers, errors)
    scoring_config(manifest, errors, workers)
    blueprint = manifest.get("blueprint")
    if isinstance(blueprint, dict):
        stage_count, edges = _check_blueprint_graph(blueprint, errors)
        _check_runner(manifest, blueprint, edges, errors)
        _check_approval_kinds(blueprint, errors)
        _check_workers_and_refs(factory_dir, blueprint, workers, errors)
    else:
        errors.append("factory: missing 'blueprint' mapping")
        stage_count = 0
    return errors, stage_count, len(workers)


def check_factory(factory_dir):
    errors, _, _ = inspect_factory(factory_dir)
    return errors


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def scoring_config(manifest, errors, workers=None):
    """Read and check the house's deterministic scorer and benchmark declarations."""
    house = manifest.get('x-house')
    if not isinstance(house, dict):
        return {}, None
    scorers = house.get('scorers', {})
    prefix = 'factory: x-house'
    sources = {}
    if not isinstance(scorers, dict):
        errors.append(f'{prefix}.scorers: expected a mapping')
    else:
        for name, scorer in scorers.items():
            label = f'{prefix}.scorers.{name}'
            if not isinstance(name, str) or not re.fullmatch(r'[a-z][a-z0-9_]*', name):
                errors.append(f'{label}: expected a snake_case scorer ID')
                continue
            if not isinstance(scorer, dict):
                errors.append(f'{label}: expected a mapping')
                continue
            source = scorer.get('source')
            if not isinstance(source, str) or source not in SCORE_SOURCES:
                errors.append(f'{label}.source: unknown source {source!r}')
                continue
            sources[name] = source
    benchmark = house.get('benchmark')
    if 'benchmark' in house:
        label = f'{prefix}.benchmark'
        if not isinstance(benchmark, dict):
            errors.append(f'{label}: expected a mapping')
        else:
            if not _nonempty(benchmark.get('name')):
                errors.append(f'{label}.name: expected a non-empty string')
            worker = benchmark.get('worker')
            if not _nonempty(worker) or (workers is not None and worker not in workers):
                errors.append(f'{label}.worker: expected a declared worker, got {worker!r}')
            last = benchmark.get('last')
            if type(last) is not int or last < 1:
                errors.append(f'{label}.last: expected a positive integer')
            metrics = benchmark.get('scorers')
            if (not isinstance(metrics, list) or not metrics
                    or any(not isinstance(name, str) or name not in sources for name in metrics)
                    or len(set(metrics)) != len(metrics)):
                errors.append(f'{label}.scorers: expected distinct declared scorer IDs')
    return sources, benchmark


def _import_source(source, where, errors):
    """Return (owner, repo, ref) from an OFS import source, or None after recording why not."""
    if isinstance(source, str):
        if not SOURCE_SHORTHAND_RE.match(source):
            errors.append(f"factory: {where}: source must be [<host>:]<owner>/<repo>[@<ref>], got {source!r}")
            return None
        text = source.strip()
        ref = None
        if "@" in text:
            text, ref = text.rsplit("@", 1)
            ref = ref.strip()
        if ":" in text.split("/", 1)[0]:
            text = text.split(":", 1)[1]
        owner, repo = text.strip().rsplit("/", 1)
        return owner.strip(), repo.strip(), ref
    if isinstance(source, dict):
        _check_unknown_keys(source, IMPORT_SOURCE_KEYS, f"{where}: source", errors)
        owner, repo = source.get("owner"), source.get("repo")
        if not _nonempty(owner) or not _nonempty(repo):
            errors.append(f"factory: {where}: source needs owner and repo")
            return None
        return owner, repo, source.get("ref")
    errors.append(f"factory: {where}: source is required (shorthand <owner>/<repo> or a mapping)")
    return None


def _shared_stages(factory_dir):
    with open(os.path.join(factory_dir, "factory.yaml"), encoding="utf-8") as handle:
        manifest = parse_yaml_mapping(handle.read())
    blueprint = manifest.get("blueprint")
    stages = blueprint.get("stages") if isinstance(blueprint, dict) else None
    return set(stages) if isinstance(stages, dict) else set()


def check_repo_file(path, factory_dir):
    """Validate a repo's factory file against the house subset of the OFS 0.2.0 import schema.

    Returns (data, errors). data is the parsed mapping when it parsed, else None.
    """
    label = f"factory: {path}"
    try:
        with open(path, encoding="utf-8") as handle:
            data = parse_yaml_mapping(handle.read())
    except OSError as exc:
        return None, [f"{label}: cannot read: {exc.strerror or exc}"]
    except YamlError as exc:
        return None, [f"{label}: {exc}"]
    errors = []
    try:
        stages = _shared_stages(factory_dir)
    except (OSError, YamlError) as exc:
        return data, [f"{label}: cannot read the shared factory in {factory_dir}: {exc}"]

    _check_unknown_keys(data, IMPORT_KEYS, path, errors)

    source = _import_source(data.get("source"), path, errors)
    if source is not None:
        owner, repo, ref = source
        if (owner, repo) != SHARED_SOURCE:
            errors.append(f"{label}: source must be the shared factory {'/'.join(SHARED_SOURCE)}, got {owner}/{repo}")
        if ref is not None:
            errors.append(f"{label}: source pins ref {ref!r}; dispatch follows the skills checkout it runs from, "
                          "so leave ref out")
    if data.get("path") != SHARED_PATH:
        errors.append(f"{label}: path must be '{SHARED_PATH}', got {data.get('path')!r}")

    for key in sorted((IMPORT_SELECTORS | {"bundles"}) - {"workers"}):
        if key in data:
            errors.append(f"{label}: '{key}' is not exported; the shared factory exports workers only")
    workers = data.get("workers")
    if not isinstance(workers, dict):
        errors.append(f"{label}: workers must be a selector mapping with include")
    else:
        _check_unknown_keys(workers, SELECTOR_KEYS, f"{path}: workers", errors)
        include = workers.get("include")
        if not isinstance(include, list) or not include:
            errors.append(f"{label}: workers.include must list at least one worker")
            include = []
        exclude = workers.get("exclude", [])
        if not isinstance(exclude, list):
            errors.append(f"{label}: workers.exclude must be a list")
            exclude = []
        for name in [*include, *exclude]:
            if not _nonempty(name) or any(ch in name for ch in "/\\:"):
                errors.append(f"{label}: invalid worker selector {name!r}")
            elif not os.path.isfile(os.path.join(factory_dir, "workers", name, "worker.md")):
                errors.append(f"{label}: workers selects '{name}', which the shared factory does not have")

    house = data.get("x-house")
    if not isinstance(house, dict):
        errors.append(f"{label}: x-house mapping is required (repo and differences)")
        return data, errors
    _check_unknown_keys(house, HOUSE_REPO_FILE_KEYS, f"{path}: x-house", errors)
    repo = house.get("repo")
    if not isinstance(repo, dict) or not all(_nonempty(repo.get(k)) for k in HOUSE_REPO_KEYS):
        errors.append(f"{label}: x-house.repo needs owner and name")
    else:
        _check_unknown_keys(repo, HOUSE_REPO_KEYS, f"{path}: x-house.repo", errors)
    differences = house.get("differences")
    if not isinstance(differences, list):
        errors.append(f"{label}: x-house.differences must be a list ([] when the repo has none)")
        return data, errors
    for idx, item in enumerate(differences):
        where = f"{label}: x-house.differences[{idx}]"
        if not isinstance(item, dict):
            errors.append(f"{where} must be a mapping with stage and note")
            continue
        _check_unknown_keys(item, DIFFERENCE_KEYS, f"{path}: x-house.differences[{idx}]", errors)
        if item.get("stage") not in stages:
            errors.append(f"{where}: stage {item.get('stage')!r} is not a shared factory stage")
        if not _nonempty(item.get("note")):
            errors.append(f"{where}: note is required")
    return data, errors


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1:
        print("usage: check_factory.py [factory_dir]", file=sys.stderr)
        return 2
    factory_dir = args[0] if args else os.path.join(ROOT, "factory")
    errors, stage_count, worker_count = inspect_factory(factory_dir)
    for err in errors:
        print("FAIL", err)
    print(f"factory: {stage_count} stages, {worker_count} workers, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
