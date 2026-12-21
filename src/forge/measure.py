"""Change-local verification measurements. No command or rule is evaluated as code."""
from collections import Counter
import ast
import io
import json
from pathlib import Path
import re
import tokenize
import xml.etree.ElementTree as ET

import yaml

from . import gitio, store
from .validate import Issue

LEDGER = "docs/system/DEBT.md"
BASELINE = ".forge/skip-baseline.json"
RULES = ".forge/rules"
_MARKER = re.compile(r"\b(?:TODO|FIXME|HACK|XXX)\b.*", re.I)


def _comments(blob):
    return [tok for tok in tokenize.tokenize(io.BytesIO(blob).readline)
            if tok.type == tokenize.COMMENT]


def _items(path, blob):
    if path == LEDGER:
        return Counter(re.findall(r"(?m)^\s*[-*] +\[ \] +(.+?)\s*$", blob.decode("utf8")))
    return Counter(m.group().strip() for token in _comments(blob)
                   if (m := _MARKER.search(token.string)))


def debt(repo, base):
    previous = gitio.blob_at(repo, base, LEDGER)
    if not (repo / LEDGER).is_file():
        if previous is not None:
            return {"status": "fail", "reason": "debt ledger removed"}
        return {"status": "pending", "reason": "no debt ledger", "fix": f"create {LEDGER}"}
    introduced = []
    try:
        paths = {p for p in gitio.changed_files(repo, base) if p.endswith(".py")}
        for path in sorted(paths | {LEDGER}):
            target = repo / path
            if not target.is_file() or target.is_symlink():
                continue
            before = _items(path, gitio.blob_at(repo, base, path) or b"")
            after = _items(path, target.read_bytes())
            introduced.extend({"path": path, "item": text} for text in (after-before).elements())
    except (OSError, ValueError, SyntaxError, tokenize.TokenError) as exc:
        return {"status": "unavailable", "reason": str(exc)}
    return {"status": "fail" if introduced else "pass", "introduced": introduced,
            "base": base, "ledger": LEDGER, "python_files_checked": len(paths)}


def junit(path: Path):
    """Read a new test process report, retaining identities rather than only counts."""
    cases = ET.parse(path).findall(".//testcase")
    if not cases or any(not c.get("name") or not c.get("classname") for c in cases):
        raise ValueError("missing or unnamed JUnit cases")
    return {"total": len(cases), "skipped": sorted(
        c.attrib["classname"] + "::" + c.attrib["name"] for c in cases if c.find("skipped") is not None)}


def skips(repo, observed, base=None):
    path = repo / BASELINE
    original = gitio.blob_at(repo, base, BASELINE) if base else None
    if not path.is_file():
        if original is not None:
            return {"status": "unavailable", "reason": "skip baseline removed"}
        return {"status": "pending", "reason": "no skip baseline", "fix": f"provide {BASELINE}"}
    try:
        baseline = json.loads(path.read_text(encoding="utf8"))["skipped"]
        if not isinstance(baseline, list) or any(not isinstance(x, str) or "::" not in x for x in baseline):
            raise ValueError("invalid skipped identities")
        if (not isinstance(observed, dict) or type(observed.get("total")) is not int
                or observed["total"] <= 0 or not isinstance(observed.get("skipped"), list)
                or len(observed["skipped"]) > observed["total"]
                or any(not isinstance(x, str) for x in observed["skipped"])):
            raise ValueError("no valid fresh JUnit results from the test command")
        allowed = Counter(baseline)
        if original is not None:
            prior = json.loads(original)["skipped"]
            if not isinstance(prior, list) or not all(isinstance(x, str) for x in prior):
                raise ValueError("invalid base skip identities")
            allowed &= Counter(prior)
        added = sorted((Counter(observed["skipped"]) - allowed).elements())
        return {"status": "fail" if added else "pass", "baseline": BASELINE,
                "baseline_skips": sum(allowed.values()), "total": observed["total"],
                "skipped_count": len(observed["skipped"]), "new_skips": added}
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {"status": "unavailable", "reason": str(exc)}


def _check_rule(repo, rule, claims):
    if not isinstance(rule, dict) or set(rule) != {"claim", "path", "symbol", "order"}:
        raise ValueError("expected claim, path, symbol and order")
    claim, path, symbol, order = (rule[k] for k in ("claim", "path", "symbol", "order"))
    if not all(isinstance(x, str) and x for x in (claim, path, symbol)) or claim not in claims:
        raise ValueError("rule must name a current ratified claim, file and function")
    if not isinstance(order, list) or len(order) < 2 or not all(isinstance(x, str) and x.isidentifier() for x in order):
        raise ValueError("order must contain at least two call names")
    target = (repo / path).resolve()
    if not target.is_relative_to(repo.resolve()) or target.suffix != ".py":
        raise ValueError("expected a repository-local Python source")
    blob = target.read_bytes()
    functions = [n for n in ast.walk(ast.parse(blob)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and n.name == symbol]
    if len(functions) != 1:
        raise ValueError(f"missing or ambiguous function {path}#{symbol}")
    fn = functions[0]
    if not any(fn.lineno <= tok.start[0] <= fn.end_lineno and
               re.search(r"\bforge:" + re.escape(claim) + r"(?![\w-])", tok.string)
               for tok in _comments(blob)):
        raise ValueError(f"missing forge:{claim} comment in {path}#{symbol}")
    positions = {}
    pending: list[ast.AST] = list(fn.body)
    while pending:
        node = pending.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        pending.extend(ast.iter_child_nodes(node))
        if isinstance(node, ast.Call):
            name = getattr(node.func, "id", getattr(node.func, "attr", None))
            point = (node.lineno, node.col_offset)
            positions[name] = min(point, positions.get(name, point))
    if any(n not in positions for n in order) or any(
            positions[a] >= positions[b] for a, b in zip(order, order[1:])):
        raise ValueError(f"{path}#{symbol} expected source call order {order}")


def conformance(repo, item=None):
    root = repo / RULES
    paths = {p.relative_to(repo).as_posix() for p in root.rglob("*") if p.suffix in (".yaml", ".yml")}
    if gitio.is_repo(repo):
        paths.update(p for p in gitio.git(repo, "ls-files", "-z", "--", RULES).split("\0")
                     if p.endswith((".yaml", ".yml")))
        if gitio.has_commits(repo):
            from .impact import resolve_base
            base = resolve_base(repo, item) if item is not None else "HEAD"
            paths.update(p for p in gitio.git(repo, "ls-tree", "-rz", "--name-only", base, "--", RULES).split("\0")
                         if p.endswith((".yaml", ".yml")))
    if not paths:
        return []
    claims = {c.id for c in store.load_store(repo) if not c.is_candidate and c.status != "retired"}
    issues = []
    for path in sorted(paths):
        try:
            target = repo / path
            if not target.resolve().is_relative_to(repo.resolve()):
                raise ValueError("rule outside repository")
            _check_rule(repo, yaml.safe_load(target.read_text(encoding="utf8")), claims)
        except (OSError, ValueError, SyntaxError, tokenize.TokenError, yaml.YAMLError) as exc:
            issues.append(Issue("ERROR", "drift.rules_conformance", path, str(exc),
                                "restore the claim binding and required source order"))
    return issues
