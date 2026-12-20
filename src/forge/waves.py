"""Deterministic dependency planning without worker launch."""
from itertools import combinations
import re

from . import anchor, store, taskstate
from .guard import _matches_scope


def _tags(text, key):
    return [part.strip() for value in re.findall(r"\[" + key + r":\s*([^\]]*)\]", text, re.I)
            for part in value.split(",") if part.strip()]


def _conflict(a, b):
    if not a["scope"] or not b["scope"]:
        return "unknown scope"
    def contracts(t):
        return set(t["contracts"])
    shared = contracts(a) & contracts(b)
    if shared:
        return "shared contract: " + ", ".join(sorted(shared))
    for x in a["scope"]:
        for y in b["scope"]:
            x, y = x.casefold(), y.casefold()
            if "migrations" in x.split("/") and "migrations" in y.split("/"):
                return "migration ordering"
            if _matches_scope(x, y) or _matches_scope(y, x):
                return f"overlapping paths: {x}, {y}"
            if any(ch in x for ch in "*?[") and any(ch in y for ch in "*?["):
                return "unproven disjoint globs"
    return ""


def plan(item):
    tasks = {t["number"]: t for t in taskstate.list_tasks(item)}
    claims = [c for c in store.load_store(item.repo)
              if c.id.startswith(("ARC-", "API-", "DAT-"))
              and not c.is_candidate and c.status != "retired"]
    for task in tasks.values():
        tags = set(_tags(task["text"], "contract"))
        tags.update(re.findall(r"\b(?:API|DAT|ARC)-[\w-]+", task["text"]))
        for claim in claims:
            for raw in claim.anchors:
                ref = anchor.parse_anchor(raw)
                if any(_matches_scope(ref.path, pattern) or
                       (ref.is_dir and (pattern.startswith(ref.path) or "*" in pattern))
                       for pattern in task["scope"]):
                    tags.add(claim.id)
        task["contracts"] = sorted(tags)
    deps = {}
    for n, task in tasks.items():
        tags = _tags(task["text"], "depends")
        if any(not tag.isdecimal() or int(tag) not in tasks for tag in tags):
            raise ValueError(f"task {n} has missing dependency: {tags}")
        deps[n] = {int(tag) for tag in tags}

    visited = set()
    def visit(n, stack):
        if n in stack:
            raise ValueError("dependency cycle: " + " -> ".join(map(str, stack[stack.index(n):]+[n])))
        if n not in visited:
            for dep in sorted(deps[n]):
                visit(dep, stack+[n])
            visited.add(n)
    for n in tasks:
        visit(n, [])

    done = {n for n, t in tasks.items() if t["state"] == "done"}
    waiting = {n for n, t in tasks.items() if t["state"] == "ready"}
    conflicts = {(a, b): reason for a, b in combinations(sorted(waiting), 2)
                 if (reason := _conflict(tasks[a], tasks[b]))}
    groups = []
    while waiting:
        group = []
        for n in sorted(waiting):
            if deps[n] <= done and not any((other, n) in conflicts for other in group):
                group.append(n)
        if not group:
            break
        groups.append(group)
        waiting.difference_update(group)
        done.update(group)
    return dict(waves=groups, tasks=list(tasks.values()), blocked=sorted(set(tasks)-done),
                dependencies={n: sorted(d) for n, d in deps.items()},
                conflicts=[dict(tasks=list(pair), reason=why) for pair, why in conflicts.items()])
