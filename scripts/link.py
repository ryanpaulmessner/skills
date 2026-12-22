#!/usr/bin/env python3
"""Link exactly the house skills into each harness skill dir.

Dry run by default; pass --apply to change anything. Only symlinks are ever
created or removed; real directories in the harness dirs are left alone.
--replace-from PATH also removes links that point into PATH (an old skill repo).
"""
import argparse, json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
CONTRACT = os.path.join(SKILLS, "dispatch", "scripts", "consumer_contract.json")
TARGETS = [os.path.expanduser("~/.claude/skills"), os.path.expanduser("~/.agents/skills")]
DECLARATION = os.path.expanduser("~/.config/docket/consumer-contract/launcher.json")


def is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def contract_version():
    with open(CONTRACT, encoding="utf-8") as handle:
        data = json.load(handle)
    version = data.get("version") if isinstance(data, dict) else None
    if not is_positive_int(version):
        raise ValueError(f"invalid consumer contract version in {CONTRACT}: {version!r}")
    return version


def plan_declaration(path, version):
    folder = os.path.dirname(path)
    parent = os.path.dirname(folder)
    for check_path in (parent, folder, path):
        if os.path.islink(check_path):
            raise ValueError(f"refusing to write consumer contract declaration through symlink: {check_path}")
    desired = json.dumps({"version": version}, separators=(",", ":")) + "\n"
    if not os.path.lexists(path):
        return desired
    try:
        with open(path, encoding="utf-8") as handle:
            existing = json.load(handle)
    except (OSError, ValueError):
        return desired
    if not isinstance(existing, dict) or set(existing) != {"version"} or not is_positive_int(existing["version"]):
        return desired
    if existing["version"] > version:
        print(f"warning: {path} declares version {existing['version']} > {version}; leaving unchanged",
              file=sys.stderr)
        return None
    if existing["version"] == version:
        return None
    return desired


def write_declaration(path, content):
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder,
                                         prefix=".launcher.", suffix=".tmp", delete=False) as tmp:
            tmp_path = tmp.name
            tmp.write(content)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--replace-from", action="append", default=[])
    ap.add_argument("--codex-docket", action="store_true",
                    help="also link skills in the dedicated Docket Codex home")
    args = ap.parse_args()
    try:
        version = contract_version()
        declaration = plan_declaration(DECLARATION, version)
    except (OSError, ValueError) as exc:
        print(f"link: {exc}", file=sys.stderr)
        return 1
    targets = list(TARGETS)
    if args.codex_docket:
        home = os.environ.get("CODEX_DOCKET_HOME") or "~/.codex-docket"
        targets.append(os.path.join(os.path.expanduser(home), "skills"))
    old_roots = [os.path.realpath(os.path.expanduser(p)) for p in args.replace_from]
    house = sorted(d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))
    actions = []

    for target in dict.fromkeys(targets):
        if args.apply:
            os.makedirs(target, exist_ok=True)
        for name in house:
            link, src = os.path.join(target, name), os.path.join(SKILLS, name)
            if os.path.islink(link):
                if os.readlink(link) == src:
                    continue
                actions.append(("relink", link, src))
            elif os.path.exists(link):
                print(f"SKIP {link}: real directory, not touching")
                continue
            else:
                actions.append(("link", link, src))
        if not os.path.isdir(target):
            continue
        for entry in sorted(os.listdir(target)):
            link = os.path.join(target, entry)
            if not os.path.islink(link) or entry in house:
                continue
            dest = os.path.realpath(link)
            ours = os.readlink(link).startswith(SKILLS + os.sep)
            old = any(dest == r or dest.startswith(r + os.sep) for r in old_roots)
            if ours or old:
                actions.append(("unlink", link, os.readlink(link)))

    for kind, link, src in actions:
        print(f"{kind:7} {link} -> {src}")
        if args.apply:
            if kind in ("relink", "unlink"):
                os.unlink(link)
            if kind in ("link", "relink"):
                os.symlink(src, link)
    count = len(actions)
    if declaration is not None:
        print(f"declare {DECLARATION} -> {declaration.strip()}")
        count += 1
        if args.apply:
            write_declaration(DECLARATION, declaration)
    print(f"{count} actions{'' if args.apply else ' (dry run; pass --apply)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
