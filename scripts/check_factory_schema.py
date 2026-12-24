#!/usr/bin/env python3
"""Validate factory.yaml and worker.md frontmatter against pinned OFS 0.2.0 JSON Schemas (Draft 2020-12).

Run with:
  uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py [factory_dir]
"""
import json
import os
import sys

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SCHEMA_DIR = os.path.join(ROOT, "factory", "schemas")
SCHEMA_FILES = (
    "factory.schema.json",
    "worker.schema.json",
    "common.schema.json",
    "import.schema.json",
)


class UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate YAML mapping keys per OFS 0.2.0 §3."""


def _construct_mapping(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"duplicate key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_mapping,
)


def load_yaml_mapping(text, label):
    data = yaml.load(text, Loader=UniqueKeyLoader)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"{label}: expected a YAML mapping at top level")
    return data


def load_frontmatter(text, label):
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"{label}: missing opening '---' frontmatter fence")
    close = None
    for i in range(1, len(lines)):
        if lines[i] == "---":
            close = i
            break
    if close is None:
        raise ValueError(f"{label}: missing closing '---' frontmatter fence")
    return load_yaml_mapping("\n".join(lines[1:close]), label)


def build_validators(schema_dir):
    base_uri = "https://openfactoryspec.local/schemas/"
    resources = []
    schemas = {}
    for filename in SCHEMA_FILES:
        path = os.path.join(schema_dir, filename)
        with open(path, encoding="utf-8") as handle:
            schema = json.load(handle)
        Draft202012Validator.check_schema(schema)
        schemas[filename] = schema
        resources.append((base_uri + filename, Resource.from_contents(schema)))

    registry = Registry().with_resources(resources)
    factory_schema = dict(schemas["factory.schema.json"])
    factory_schema["$id"] = base_uri + "factory.schema.json"
    worker_schema = dict(schemas["worker.schema.json"])
    worker_schema["$id"] = base_uri + "worker.schema.json"
    return (
        Draft202012Validator(factory_schema, registry=registry),
        Draft202012Validator(worker_schema, registry=registry),
    )


def format_path(err):
    parts = [str(p) for p in err.absolute_path]
    return ".".join(parts) if parts else "<root>"


def validate_factory(factory_dir, schema_dir=None):
    errors = []
    if schema_dir is None:
        candidate = os.path.join(factory_dir, "schemas")
        schema_dir = candidate if os.path.isdir(candidate) else DEFAULT_SCHEMA_DIR

    factory_validator, worker_validator = build_validators(schema_dir)

    manifest_path = os.path.join(factory_dir, "factory.yaml")
    if not os.path.isfile(manifest_path):
        errors.append(f"factory.yaml: missing at {manifest_path}")
        return errors, 0

    try:
        with open(manifest_path, encoding="utf-8") as handle:
            manifest = load_yaml_mapping(handle.read(), "factory.yaml")
    except (yaml.YAMLError, ValueError) as exc:
        errors.append(f"factory.yaml: {exc}")
        return errors, 0

    for err in sorted(factory_validator.iter_errors(manifest), key=lambda e: ([str(p) for p in e.absolute_path], e.message)):
        errors.append(f"factory.yaml: {format_path(err)}: {err.message}")

    workers_dir = os.path.join(factory_dir, "workers")
    worker_count = 0
    if not os.path.isdir(workers_dir):
        errors.append("workers: missing workers/ directory")
        return errors, 0

    for name in sorted(os.listdir(workers_dir)):
        wdir = os.path.join(workers_dir, name)
        if not os.path.isdir(wdir):
            continue
        wfile = os.path.join(wdir, "worker.md")
        label = f"workers/{name}/worker.md"
        if not os.path.isfile(wfile):
            errors.append(f"{label}: missing worker.md")
            continue
        worker_count += 1
        try:
            with open(wfile, encoding="utf-8") as handle:
                fm = load_frontmatter(handle.read(), label)
        except (yaml.YAMLError, ValueError) as exc:
            errors.append(f"{label}: {exc}")
            continue
        for err in sorted(worker_validator.iter_errors(fm), key=lambda e: ([str(p) for p in e.absolute_path], e.message)):
            errors.append(f"{label}: {format_path(err)}: {err.message}")

    return errors, worker_count


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1:
        print("usage: check_factory_schema.py [factory_dir]", file=sys.stderr)
        return 2
    factory_dir = args[0] if args else os.path.join(ROOT, "factory")
    errors, worker_count = validate_factory(factory_dir)
    for err in errors:
        print("FAIL", err)
    print(f"schema: factory.yaml + {worker_count} workers validated against OFS 0.2.0, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
