"""Deterministic local context with explicit costs and exclusions."""
from __future__ import annotations

import math
import re


from . import anchor, derive, gitio, spec, store
from .change import Change
from .guard import _matches_scope, _scopes

_PRIORITY = ("task", "requirement", "invariant", "symbol", "test", "dependency", "scope", "candidate")


def build(item: Change, number: int, budget: int) -> dict:
    if type(number) is not int or number < 1 or number > len(item.tasks()):
        raise ValueError("select an existing task number")
    if type(budget) is not int or budget < 1:
        raise ValueError("budget must be a positive integer")
    repo = item.repo.resolve()
    text = item.tasks()[number - 1][1]
    reqs = set(re.findall(r"\bREQ-[\w-]+", text))
    scopes = _scopes(text)
    entries = {}

    def add(kind, source, body, **metadata):
        if body:
            entries[kind, source] = dict(kind=kind, source=source, text=body,
                                         tokens=math.ceil(len(body) / 4), **metadata)

    def local(rel):
        path = (repo / rel).resolve()
        if not path.is_relative_to(repo) or not path.is_file() or ".git" in path.relative_to(repo).parts:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")

    add("task", f"{item.relative}/tasks.md#{number}", text)
    for path in sorted((item.root / "spec").rglob("*.md")):
        rel = path.relative_to(item.repo).as_posix()
        delta = spec.parse_delta(local(rel), rel, path.parent.name)
        for section in delta.sections.values():
            for req in section:
                if req.id in reqs:
                    add("requirement", f"{rel}#{req.id}", req.text)

    tracked = gitio.is_repo(repo)
    if tracked:
        files = gitio.git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z").split("\0")
    else:
        files = [p.relative_to(repo).as_posix() for p in repo.rglob("*") if p.is_file()]
    scoped = {f for f in files if f and any(_matches_scope(f, s) for s in scopes)}
    drifts = {}
    if tracked and gitio.has_commits(repo):
        drifts = {d.claim_id: d for d in anchor.classify_store(repo, paths=frozenset(scoped))}
        edges = derive.build_deps(repo)["edges"]
        neighbors = {dep for f in scoped for dep in edges.get(f, [])}
        neighbors.update(f for f, deps in edges.items() if scoped.intersection(deps))
        for rel in sorted(neighbors - scoped):
            add("dependency", rel, local(rel))

    for claim in store.load_store(repo):
        refs = [anchor.parse_anchor(raw) for raw in claim.anchors]
        related = [r for r in refs if r.path in scoped or
                   (r.is_dir and any(f.startswith(r.path) for f in scoped))]
        if claim.id not in text and not (related and claim.id.startswith("INV-")):
            continue
        if claim.status == "retired":
            continue
        kind = "candidate" if claim.is_candidate else "invariant"
        drift = drifts.get(claim.id)
        status = drift.status.value if drift and drift.status else "unclassified"
        add(kind, f"{claim.file}:{claim.line}", f"{claim.id}: {claim.title}\n{claim.prose}",
            drift=status, stale=drift.changed if drift and drift.status else None)
        for ref in related:
            if ref.symbol:
                add("symbol", str(ref), ref.symbol)
        for evidence in claim.evidence:
            if evidence.startswith("test:"):
                rel = evidence[5:].strip().split("::")[0]
                add("test", rel, local(rel))

    for rel in sorted(scoped):
        body = local(rel)
        add("scope", rel, body)
        for name in re.findall(r"^\s*(?:async )?(?:class|def|function) (\w+)", body, re.M):
            add("symbol", f"{rel}#{name}", name)
    for rel in sorted(files):
        if reqs and rel.startswith("tests/") and rel.endswith(".py"):
            body = local(rel)
            if any(req in body for req in reqs):
                add("test", rel, body)

    selected, omitted = [], []
    used = required = 0
    for entry in sorted(entries.values(), key=lambda e: _PRIORITY.index(e["kind"])):
        if entry["kind"] in ("task", "requirement", "invariant"):
            required += entry["tokens"]
        if entry["kind"] == "task" or used + entry["tokens"] <= budget:
            selected.append(entry)
            used += entry["tokens"]
        else:
            omitted.append(dict(kind=entry["kind"], source=entry["source"], tokens=entry["tokens"],
                                reason="exceeds remaining token budget"))
    return dict(items=selected, omitted=omitted, overflow=required > budget,
                budget=budget, required_tokens=required, used_tokens=used)
