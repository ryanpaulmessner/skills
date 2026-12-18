#!/usr/bin/env python3
"""Gate for the house skill set: manifest coverage, names, collisions, source refs, always-on budget."""
import fnmatch, glob, os, re, shlex, subprocess, sys

# python -I (as the Stop hook runs these) leaves the script's folder off the import path.
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import house_toml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MODES = {"own", "adopt", "adapt", "merge"}


def front_matter(path):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    fm = {}
    key = None
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            fm[key] = m.group(2).strip().strip('"').strip("'")
        elif key and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm


def always_on_tokens(name, fm):
    if fm.get("disable-model-invocation", "").lower() == "true":
        return 0
    return (len(name) + len(fm.get("description", ""))) // 4


def plain_scalar_hazards(path):
    """Unquoted front-matter values that strict YAML parsers (pi) reject: ': ' or ' #' inside, or a leading indicator."""
    text = open(path, encoding="utf-8").read()
    end = text.find("\n---", 4)
    bad = []
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s+(.+)$", line)
        if not m or m.group(2)[0] in "\"'|>":
            continue
        value = m.group(2)
        if ": " in value or " #" in value or value[0] in "[]{}&*!%@`,?-":
            bad.append(m.group(1))
    return bad


def resolve_ref(ref, sources):
    """Return an error string if `source:path` (globs allowed) matches nothing under the source's path."""
    name, _, rel = ref.partition(":")
    if name not in sources:
        return f"unknown source in '{ref}'"
    root = os.path.expanduser(sources[name].get("path", ""))
    if not os.path.isdir(root):
        return None  # Report missing checkouts once per source, not per ref.
    if not rel or not glob.glob(os.path.join(root, rel)):
        return f"'{ref}' matches nothing under {sources[name].get('path')}"
    return None


def upstream_skill_dirs(source, files=None):
    """Repo-relative dirs holding a SKILL.md under the source's `scope` prefix.

    files: repo-relative file paths (e.g. `git ls-tree` of a commit); default walks the checkout.
    """
    scope = source.get("scope", "").strip("/")
    if files is None:
        root = os.path.expanduser(source.get("path", ""))
        files = []
        for dirpath, dirnames, filenames in os.walk(os.path.join(root, scope) if scope else root):
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            if "SKILL.md" in filenames:
                files.append(os.path.relpath(os.path.join(dirpath, "SKILL.md"), root))
    return sorted(
        os.path.dirname(f) for f in files
        if os.path.basename(f) == "SKILL.md" and (not scope or f.startswith(scope + "/"))
    )


def ref_covers(pattern, path):
    """True if a ref path pattern (globs allowed) matches `path` or one of its ancestor dirs."""
    parts = path.split("/")
    pattern = pattern.rstrip("/")
    return any(fnmatch.fnmatchcase("/".join(parts[:i]), pattern) for i in range(1, len(parts) + 1))


def unmapped(catalog, source_name, dirs):
    """Dirs not covered by any [[skill]]/[[drop]] ref of this source."""
    refs = [r for e in catalog.get("skill", []) for r in e.get("from", [])]
    refs += [d.get("from", "") for d in catalog.get("drop", [])]
    pats = [r.partition(":")[2] for r in refs if r.partition(":")[0] == source_name]
    return [d for d in dirs if not any(ref_covers(p, d) for p in pats)]


# A home-relative or absolute path into the private work workspace. Matches the prefix only.
PRIVATE_PATH = re.compile(r"(?:~|\$HOME|/[^\s'\"`]*)/" + "/".join(["dev", "work"]) + r"\b")


def private_path_hits(root):
    """(path, line) for each tracked file outside builds/ that names a private workspace path.

    Outside a git checkout there are no tracked files, so nothing is scanned.
    """
    listed = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True)
    if listed.returncode != 0:
        return []
    hits = []
    for rel in listed.stdout.decode("utf-8", "replace").split("\0"):
        if not rel or rel.split("/", 1)[0] == "builds":
            continue
        try:
            with open(os.path.join(root, rel), "rb") as handle:
                data = handle.read()
        except OSError:
            continue  # Still in the index but deleted from the worktree.
        if b"\0" in data:
            continue
        for number, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
            if PRIVATE_PATH.search(line):
                hits.append((rel, number))
    return hits


def main():
    errors = []
    with open(os.path.join(ROOT, "catalog.toml"), "rb") as handle:
        catalog = house_toml.load(handle)
    sources = catalog.get("sources", {})
    entries = catalog.get("skill", [])
    names = [e.get("name") for e in entries]

    for dup in sorted({n for n in names if names.count(n) > 1}):
        errors.append(f"catalog: skill '{dup}' listed more than once")
    for e in entries:
        n = e.get("name", "?")
        if e.get("mode") not in MODES:
            errors.append(f"catalog: '{n}' mode must be one of {sorted(MODES)}")
        if not e.get("job"):
            errors.append(f"catalog: '{n}' has no job")
        if e.get("mode") != "own" and not e.get("from"):
            errors.append(f"catalog: '{n}' is {e.get('mode')} but lists no 'from'")
        for ref in e.get("from", []):
            err = resolve_ref(ref, sources)
            if err:
                errors.append(f"catalog: '{n}' from: {err}")
    for d in catalog.get("drop", []):
        if not d.get("reason"):
            errors.append(f"catalog: drop '{d.get('from')}' has no reason")
        err = resolve_ref(d.get("from", ""), sources)
        if err:
            errors.append(f"catalog: drop from: {err}")
    for sname, src in sources.items():
        root = os.path.expanduser(src.get("path", ""))
        if not os.path.isdir(root):
            message = f"upstream: {sname}: source path {src.get('path')} missing"
            if root and src.get("repo"):
                message += "; run " + shlex.join(["git", "clone", src["repo"], root])
            errors.append(message)
            continue
        for d in unmapped(catalog, sname, upstream_skill_dirs(src)):
            errors.append(f"upstream: {sname}:{d} has no [[skill]] or [[drop]] entry")

    readme = os.path.join(ROOT, "README.md")
    if not os.path.isfile(readme):
        errors.append("README.md: missing skill index")
    else:
        with open(readme, encoding="utf-8") as f:
            index = re.findall(r"^- \[([^]]+)\]\(skills/\1/SKILL\.md\) .+", f.read(), re.M)
        for name in sorted(set(names) | set(index)):
            if name not in names:
                errors.append(f"README.md: unknown skill '{name}'")
            elif index.count(name) != 1:
                errors.append(f"README.md: expected one '- [{name}](skills/{name}/SKILL.md) ...' entry")

    skills_dir = os.path.join(ROOT, "skills")
    dirs = sorted(d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d)))
    for d in sorted(set(dirs) - set(names)):
        errors.append(f"skills/{d}: no catalog entry")
    for n in sorted(set(names) - set(dirs)):
        errors.append(f"catalog: '{n}' has no skills/{n}/ directory")

    always_on = 0
    for d in dirs:
        path = os.path.join(skills_dir, d, "SKILL.md")
        if not os.path.isfile(path):
            errors.append(f"skills/{d}: missing SKILL.md")
            continue
        fm = front_matter(path)
        if fm is None:
            errors.append(f"skills/{d}/SKILL.md: missing front matter")
            continue
        if fm.get("name") != d:
            errors.append(f"skills/{d}/SKILL.md: name '{fm.get('name')}' must equal directory name")
        if not NAME_RE.match(d):
            errors.append(f"skills/{d}: name must be lowercase words joined by hyphens")
        if not fm.get("description"):
            errors.append(f"skills/{d}/SKILL.md: missing description")
        for key in plain_scalar_hazards(path):
            errors.append(f"skills/{d}/SKILL.md: quote the '{key}' value; strict YAML (pi) rejects it unquoted")
        always_on += always_on_tokens(d, fm)

    for path, number in private_path_hits(ROOT):
        errors.append(f"private path: {path}:{number} names a private workspace path; name the role instead")

    budget = catalog.get("budget", {}).get("always_on_tokens", 0)
    if budget and always_on > budget:
        errors.append(f"budget: always-on ~{always_on} tokens exceeds {budget}")

    for e in errors:
        print("FAIL", e)
    print(f"{len(dirs)} skills, always-on ~{always_on}/{budget} tokens, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
