"""Local, input-bound review records for requirements and technical quality."""

from __future__ import annotations

import hashlib
import json
import tempfile
import os
from datetime import datetime, timezone

from . import gitio, impact, spec
from .change import Change

_STORE = "quality/reviews.json"
_KINDS = {"spec", "technical", "branch"}
_VERDICTS = {"approve", "changes"}
_ROUND_LIMIT = 3


def _requirements(item: Change) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for path in spec.delta_files(item.repo, item.relative):
        delta = spec.parse_delta((item.repo / path).read_text(encoding="utf-8"),
                                 path, spec.capability_of(path, item.relative))
        for reqs in delta.sections.values():
            for req in reqs:
                result[req.id] = [title for _, title in req.scenarios()]
    return result


def _inputs(item: Change) -> dict:
    base = impact.resolve_base(item.repo, item)
    paths = [p for p in gitio.changed_files(item.repo, base)
             if p != f"{item.relative}/{_STORE}"
             and not p.endswith("/verification.json")
             and not p.startswith("docs/system/derived/")]
    digest = hashlib.sha256()
    for path in paths:
        target = item.repo / path
        digest.update(path.encode() + b"\0")
        try:
            if target.is_symlink():
                digest.update(os.readlink(target).encode())
            else:
                digest.update(target.read_bytes())
        except OSError:
            digest.update(b"<missing>")
        digest.update(b"\0")
    return {"base": base, "paths": paths, "digest": digest.hexdigest()}


def _read(item: Change) -> dict:
    path = item.root / _STORE
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or not isinstance(raw.get("records"), list):
            raise ValueError("invalid review history")
        return raw
    except FileNotFoundError:
        return {"records": []}


def packet(item: Change) -> dict:
    requirements = _requirements(item)
    diff = [{"path": path, "status": "changed"} for path in _inputs(item)["paths"]]
    evidence = []
    evidence_dir = item.root / "evidence"
    if evidence_dir.is_dir():
        evidence = [p.relative_to(item.root).as_posix() for p in sorted(evidence_dir.rglob("*")) if p.is_file()]
    report = item.root / "verification.json"
    if report.is_file():
        evidence.append("verification.json")
    inputs = _inputs(item)
    patch = gitio.git(item.repo, "diff", "--no-ext-diff", "--no-textconv", inputs["base"],
                      "--", ".", f":(exclude){item.relative}/{_STORE}", ":(exclude)docs/system/derived")
    for row in diff:
        path = item.repo / row["path"]
        if not path.exists():
            row["status"] = "deleted"
        elif not path.is_symlink() and row["path"] not in patch:
            row["status"] = "added or untracked"
            if path.is_file() and path.stat().st_size <= 65536:
                row["preview"] = path.read_text(encoding="utf8", errors="replace")
    if (item.root / "quality/tdd.json").exists():
        evidence.append("quality/tdd.json")
    return {"change": item.name, "scenarios": requirements, "diff": diff, "patch": patch,
            "evidence": evidence, "inputs": inputs}


def record(item: Change, kind: str, req: str, verdict: str, evidence,
           *, reviewer: str, scenarios=(), severity: str = "", location: str = "",
           reproduction: str = "", correction: str = "") -> dict:
    if kind not in _KINDS or verdict not in _VERDICTS or not reviewer.strip():
        raise ValueError("invalid review kind, verdict or reviewer")
    if kind == "branch" and req:
        raise ValueError("branch review must have an empty requirement")
    requirements = _requirements(item)
    if kind != "branch" and req not in requirements:
        raise ValueError(f"unknown requirement {req!r}")
    scenario_set = list(dict.fromkeys(str(s) for s in scenarios))
    if kind == "spec" and verdict == "approve" and not set(requirements[req]).issubset(scenario_set):
        raise ValueError("approval must cover every requirement scenario")
    if kind == "technical" and verdict == "changes" and not all((severity, location, reproduction, correction)):
        raise ValueError("technical finding requires severity, location, reproduction and correction")
    if not evidence or not all(str(ref).strip() for ref in evidence):
        raise ValueError("provide evidence references")
    if verdict == "changes" and not correction.strip():
        raise ValueError("changes require a correction")
    data = _read(item)
    rounds = [r for r in data["records"] if r.get("kind") == kind and r.get("req") == req]
    if len(rounds) >= _ROUND_LIMIT:
        raise ValueError("review round limit reached; escalate to a human decision")
    entry = {"kind": kind, "req": req, "verdict": verdict, "evidence": list(evidence),
             "reviewer": reviewer, "scenarios": scenario_set, "severity": severity,
             "location": location, "reproduction": reproduction, "correction": correction,
             "inputs": _inputs(item), "created": datetime.now(timezone.utc).isoformat()}
    data["records"].append(entry)
    path = item.root / _STORE
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf8") as file:
            json.dump(data, file, indent=2, sort_keys=True)
            file.write("\n")
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)
    return entry


def summary(item: Change) -> dict:
    records = _read(item)["records"]
    current = _inputs(item)
    out: dict = {"spec": {}, "technical": {}, "branch": {}, "escalated": False}
    counts = {}
    for entry in records:
        kind, req = entry["kind"], entry["req"]
        key = (kind, req)
        counts[key] = counts.get(key, 0) + 1
        decision = {**entry, "valid": entry["inputs"] == current,
                    "resolution": "closed" if entry["verdict"] == "approve" else "open"}
        if kind == "branch":
            out[kind] = decision
        else:
            out[kind][req] = decision
        if counts[key] >= _ROUND_LIMIT and (not decision["valid"] or decision["resolution"] == "open"):
            out["escalated"] = True
    return out
