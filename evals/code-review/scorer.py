"""Deterministic scorer for code-review answers against gold labels (spec decisions 5-7).

Pure: no model, no SkillOpt, no I/O. Python 3.9+.

A review ends with a fenced block whose info string is `findings`. Its body is a JSON list, one object per
finding, each with string fields `axis` (standards | spec | risk), `rule`, `file` and `lines` ("12" or "12-18").
An empty list `[]` means no findings. A missing or unparsable block is a format failure and scores 0.

A finding matches a gold label when axis, rule and file are equal and the line ranges overlap after widening
each range by 5 lines. A gold label matches at most once (maximum one-to-one matching). A finding that matches
only on file and lines is reported as a near miss and does not count as a match.
"""
import json
import re

LINE_SLOP = 5
AXES = ("standards", "spec", "risk")

_BLOCK_RE = re.compile(r"^```findings[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
_LINES_RE = re.compile(r"^\s*(\d+)(?:\s*-\s*(\d+))?\s*$")


class FormatError(ValueError):
    pass


def _span(lines):
    m = _LINES_RE.match(str(lines))
    if not m:
        raise FormatError("bad lines: %r" % (lines,))
    start = int(m.group(1))
    end = int(m.group(2) or m.group(1))
    if end < start:
        raise FormatError("lines out of order: %r" % (lines,))
    return start, end


def _normalise(entry):
    if not isinstance(entry, dict):
        raise FormatError("finding is not an object")
    for key in ("axis", "rule", "file", "lines"):
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            raise FormatError("finding lacks %s" % key)
    if entry["axis"] not in AXES:
        raise FormatError("unknown axis: %r" % (entry["axis"],))
    start, end = _span(entry["lines"])
    return {"axis": entry["axis"], "rule": entry["rule"].strip(), "file": entry["file"].strip(), "start": start, "end": end}


def parse_findings(text):
    """Return the findings in the last `findings` block, or None when the block is missing or unparsable."""
    blocks = _BLOCK_RE.findall(text or "")
    if not blocks:
        return None
    try:
        raw = json.loads(blocks[-1])
        if not isinstance(raw, list):
            return None
        return [_normalise(entry) for entry in raw]
    except (ValueError, FormatError):
        return None


def _gold(label):
    start, end = _span(label["lines"])
    return {"axis": label["axis"], "rule": label["rule"], "file": label["file"], "start": start, "end": end}


def _overlaps(finding, gold):
    return (
        finding["axis"] == gold["axis"]
        and finding["rule"] == gold["rule"]
        and finding["file"] == gold["file"]
        and finding["start"] <= gold["end"] + LINE_SLOP
        and finding["end"] >= gold["start"] - LINE_SLOP
    )


def _near_miss(finding, gold):
    return (
        not _overlaps(finding, gold)
        and finding["file"] == gold["file"]
        and finding["start"] <= gold["end"] + LINE_SLOP
        and finding["end"] >= gold["start"] - LINE_SLOP
    )


def _max_matching(findings, golds):
    """Maximum one-to-one matching (Kuhn's augmenting paths). Returns {finding_index: gold_index}."""
    edges = [[j for j, g in enumerate(golds) if _overlaps(f, g)] for f in findings]
    owner = {}

    def augment(i, seen):
        for j in edges[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or augment(owner[j], seen):
                owner[j] = i
                return True
        return False

    for i in range(len(findings)):
        augment(i, set())
    return {i: j for j, i in owner.items()}


def _zero(format_failure):
    return {
        "soft": 0.0,
        "hard": 0,
        "precision": 0.0,
        "recall": 0.0,
        "tp": 0,
        "fp": 0,
        "fn": 0,
        "format_failure": format_failure,
        "near_misses": [],
    }


def score(review_text, labels):
    """Grade one review. `labels` is the fixture's gold findings; an empty list marks a clean control."""
    golds = [_gold(label) for label in labels]
    findings = parse_findings(review_text)
    if findings is None:
        return _zero(True)

    matched = _max_matching(findings, golds)
    tp = len(matched)
    fp = len(findings) - tp
    fn = len(golds) - tp
    near = [
        {"finding": i, "gold": j}
        for i, f in enumerate(findings)
        if i not in matched
        for j, g in enumerate(golds)
        if _near_miss(f, g)
    ]

    if not golds:
        clean = len(findings) == 0
        return {
            "soft": 1.0 if clean else 0.0,
            "hard": 1 if clean else 0,
            "precision": 1.0 if clean else 0.0,
            "recall": 1.0,
            "tp": 0,
            "fp": fp,
            "fn": 0,
            "format_failure": False,
            "near_misses": near,
        }

    precision = tp / len(findings) if findings else 0.0
    recall = tp / len(golds)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "soft": f1,
        "hard": 1 if (tp == len(golds) and fp == 0) else 0,
        "precision": precision,
        "recall": recall,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "format_failure": False,
        "near_misses": near,
    }


def split_mean(scores):
    """Mean of `soft` over one split's scored items. Empty splits are an error, not a zero."""
    values = [s["soft"] for s in scores]
    if not values:
        raise ValueError("empty split")
    return sum(values) / len(values)
