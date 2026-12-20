"""Local lesson proposals and advisory archive search. Never writes the claim store."""
import hashlib
import json
from pathlib import Path
import re

from . import anchor, change, gitio, store, taskstate

_REQ = re.compile(r"\bREQ-[\w-]+")
_CLAIM = re.compile(r"\b(?:ARC|API|DAT|INV|PIT|CON|CMP|CST|FLW|STR)-[\w-]+")
_PATH = re.compile(r"(?<![\w/])([\w.-]+(?:/[\w.-]+)*\.[A-Za-z0-9]+)(?:#([\w.]+))?")


def _key(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def _features(folder):
    files, symbols, requirements, claims = set(), set(), set(), set()
    paths = [folder / f for f in ("tasks.md", "impact.md", "proposal.md", "design.md", "flow.md")]
    paths.extend((folder/"spec").rglob("*.md"))
    paths.extend((folder/"lessons").glob("*.json"))
    for path in paths:
        if not path.is_file() or not path.resolve().is_relative_to(folder.resolve()):
            continue
        text = path.read_text(encoding="utf8")
        requirements.update(_REQ.findall(text))
        claims.update(_CLAIM.findall(text))
        for name, symbol in _PATH.findall(text):
            files.add(name)
            if symbol:
                symbols.add(name+"#"+symbol)
    return dict(files=files, symbols=symbols, requirements=requirements, claims=claims)


def propose(item, text, req, ref, source, *, uncertainty="Requires human confirmation"):
    if not _key(text) or not ref or not source:
        raise ValueError("provide a lesson, anchor and local evidence source")
    if req not in _features(item.root)["requirements"]:
        raise ValueError("unknown requirement")
    proof = (item.root / source).resolve()
    if not proof.is_relative_to(item.root.resolve()) or not proof.is_file() or not proof.read_bytes().strip():
        raise ValueError("missing local evidence")
    if req not in proof.read_text(encoding="utf8", errors="replace"):
        raise ValueError("source does not cite this requirement")
    parsed = anchor.parse_anchor(ref)
    head = gitio.rev_parse(item.repo, "HEAD")
    signal = anchor.classify(item.repo, parsed, baseline=parsed.sha or head)
    if signal.changed or signal.symbol_unresolved:
        raise ValueError("anchor missing, stale or unresolved")
    for claim in store.load_store(item.repo):
        if not claim.is_candidate and claim.status != "retired" and _key(text) in (
                _key(claim.title), _key(claim.prose)):
            return dict(existing=claim.id, status="already documented")
    digest = hashlib.sha256(_key(text).encode()).hexdigest()[:20]
    record = item.root / "lessons" / (digest + ".json")
    if record.exists():
        return json.loads(record.read_text(encoding="utf8"))
    verified = False
    if (item.root / "quality/tdd.json").exists():
        from .quality import matrix
        verified = any(r["verified"] and r["req"] == req for r in matrix(item)["rows"])
    proposal = dict(status="pending human review", text=text, requirement=req,
                    anchor=parsed.path + ("#" + parsed.symbol if parsed.symbol else "") + "@" + head, source=proof.relative_to(item.root).as_posix(),
                    source_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),
                    confidence="supported" if verified else "inferred", uncertainty=uncertainty,
                    change=item.name)
    taskstate._save(record, proposal)
    return proposal


def search(item):
    current = _features(item.root)
    statuses = {c.id: ("candidate" if c.is_candidate else c.status) for c in store.load_store(item.repo)}
    root = item.repo / change.ARCHIVE_DIR
    if not root.is_dir():
        return []
    rows = []
    weights = dict(symbols=8, requirements=5, files=2, claims=3)
    for folder in sorted(root.iterdir()):
        if not folder.is_dir() or folder.is_symlink():
            continue
        try:
            historical = _features(folder)
        except (OSError, UnicodeError):
            continue
        matches = {key: sorted(values & historical[key]) for key, values in current.items()}
        if not any(matches.values()):
            continue
        claims = {cid: statuses.get(cid, "unknown") for cid in matches["claims"]}
        score = sum(weights[k]*len(v) for k, v in matches.items())
        score -= sum(weights["claims"] for status in claims.values()
                     if status in ("retired", "candidate", "unknown"))
        rows.append(dict(path=folder.relative_to(item.repo).as_posix(), score=score,
                         matches=matches, claims=claims, advisory=True))
    return sorted(rows, key=lambda row: (-row["score"], row["path"]))
