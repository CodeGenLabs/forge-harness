"""Smart test runner for forge-harness.

Runs only tests relevant to modified / added files, or all tests if none
are specifically identified or --all is passed.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

_ID_RE = re.compile(
    r"\b((?:ARC|CMP|CON|INV|PIT|API|DAT|FLW|CST|STR)-(?:\d+|[a-z0-9][a-z0-9-]*)|REQ-[A-Za-z0-9_-]+)\b"
)


def _load_derived_json(repo_root: Path, name: str) -> dict:
    path = repo_root / "docs" / "system" / "derived" / name
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        return payload.get("data") or {}
    except Exception:
        return {}


def get_changed_files(repo_root: Path) -> set[str]:
    """Get list of files modified/added in working tree, branch vs main, or HEAD commit."""
    def paths(*args):
        output = subprocess.check_output(["git", *args], cwd=repo_root, stderr=subprocess.PIPE)
        return set(output.decode().split("\0")) - {""}

    try:
        changes = paths("diff", "--no-renames", "--name-only", "-z", "HEAD")
        changes.update(paths("ls-files", "-z", "--others", "--exclude-standard"))
        changes.update(paths("diff", "--no-renames", "--name-only", "-z", "main...HEAD"))
        return changes or paths("diff-tree", "--no-commit-id", "--name-only", "-r", "-z", "HEAD")
    except (OSError, UnicodeError, subprocess.CalledProcessError):
        return set()


def _add_test_ref(repo_root: Path, targets: set[str], ref: str) -> None:
    cleaned = ref.strip()
    if cleaned.startswith("test:"):
        cleaned = cleaned[len("test:"):].strip()
    file_part = cleaned.split("::", 1)[0].strip()
    if file_part.startswith("tests/") and file_part.endswith(".py"):
        if (repo_root / file_part).is_file():
            targets.add(file_part)


def _match_stem_tests(repo_root: Path, stem: str) -> set[str]:
    matched: set[str] = set()
    tests_dir = repo_root / "tests"
    for candidate in (f"tests/test_{stem}.py", f"tests/test_{stem}s.py"):
        if (repo_root / candidate).is_file():
            matched.add(candidate)
    if tests_dir.is_dir():
        for p in sorted(tests_dir.glob(f"test_{stem}_*.py")):
            if p.is_file():
                matched.add(f"tests/{p.name}")
    return matched


def resolve_test_targets(repo_root: Path, changed_files: set[str]) -> list[str]:
    """Map changed files to relevant test files under tests/ using derived graphs and naming."""
    targets: set[str] = set()
    deps_data = _load_derived_json(repo_root, "deps.json")
    reverse_deps: dict[str, list[str]] = deps_data.get("reverse") or {}
    if not reverse_deps:
        for importer, deps in (deps_data.get("edges") or {}).items():
            for dep in deps:
                reverse_deps.setdefault(dep, []).append(importer)
    tests_data = _load_derived_json(repo_root, "tests.json")
    covers_index: dict[str, list[str]] = tests_data.get("covers_index") or {}
    trace_data = _load_derived_json(repo_root, "trace.json")
    trace_ids: dict[str, dict] = trace_data.get("ids") or {}

    # Expand reverse dependency closure before choosing tests. Shared modules
    # may be several import edges away from the test files.
    frontier = set(changed_files)
    seen = set(frontier)
    while frontier:
        next_frontier = {p for path in frontier for p in reverse_deps.get(path, [])} - seen
        seen.update(next_frontier)
        frontier = next_frontier
    expanded = seen

    for rel in expanded:
        # 1. If a test file itself changed
        if rel.startswith("tests/") and rel.endswith(".py"):
            if (repo_root / rel).is_file():
                targets.add(rel)
            continue

        # 2. If a skill or companion file changed
        if "skills" in rel:
            for t in ("tests/test_skills.py", "tests/test_skill_companions.py"):
                if (repo_root / t).is_file():
                    targets.add(t)

        # 3. If a Python source file changed, resolve its dedicated tests + reverse dependency tests
        if rel.startswith("src/forge/") and rel.endswith(".py"):
            stem = Path(rel).stem
            stem_matches = _match_stem_tests(repo_root, stem)
            targets.update(stem_matches)
            # If no stem-matched test file exists, or via reverse import graph in deps.json:
            for importer in reverse_deps.get(rel, []):
                if importer.startswith("tests/") and importer.endswith(".py"):
                    if not stem_matches and (repo_root / importer).is_file():
                        targets.add(importer)

        # 4. If a spec delta or claim file changed, resolve @covers and evidence tests
        if rel.endswith(".md") and (
            rel.startswith("docs/system/") or rel.startswith("changes/")
        ):
            full_path = repo_root / rel
            if full_path.is_file():
                try:
                    text = full_path.read_text(encoding="utf-8", errors="replace")
                    for ident in set(_ID_RE.findall(text)):
                        for ref in covers_index.get(ident, []):
                            _add_test_ref(repo_root, targets, ref)
                        entry = trace_ids.get(ident) or {}
                        for ev in entry.get("evidence") or []:
                            _add_test_ref(repo_root, targets, ev)
                        for tst in entry.get("tests") or []:
                            _add_test_ref(repo_root, targets, tst)
                except Exception:
                    pass

    # 5. Any claim in trace.json whose anchor_paths intersect changed_files adds its evidence tests
    for entry in trace_ids.values():
        anchor_paths = set(entry.get("anchor_paths") or [])
        if anchor_paths & changed_files:
            for ev in entry.get("evidence") or []:
                _add_test_ref(repo_root, targets, ev)
            for tst in entry.get("tests") or []:
                _add_test_ref(repo_root, targets, tst)

    return sorted(targets)


def plan_test_targets(repo_root: Path, changed_files: set[str]) -> dict:
    """Return a conservative test plan and explain every selected test."""
    def full(reason):
        tests = sorted(p.relative_to(repo_root).as_posix()
                       for p in (repo_root / "tests").rglob("test_*.py"))
        return {"tests": tests, "full": True, "reason": reason,
                "reasons": {t: [reason] for t in tests}}

    if not changed_files:
        return full("no reliable change set")
    if any(not (repo_root / p).exists() for p in changed_files):
        return full("deleted or renamed input")
    if any(p.endswith((".yaml", ".yml", ".toml", ".ini", ".cfg", "conftest.py",
                       "requirements.txt", "test_runner.py")) for p in changed_files):
        return full("test or project configuration changed")
    try:
        index = repo_root / "docs/system/derived/deps.json"
        payload = json.loads(index.read_text(encoding="utf8"))
        data = payload["data"]
        graph = data.get("edges") or data.get("reverse")
        if not isinstance(graph, dict) or not graph or not all(
                isinstance(v, list) and all(isinstance(x, str) for x in v) for v in graph.values()):
            return full("invalid dependency graph")
        origin = payload["generated_from_commit"]
        if not re.fullmatch(r"[0-9a-f]{40}", origin):
            return full("invalid dependency index revision")
        diff = subprocess.check_output(["git", "diff", "--name-only", origin, "HEAD"],
                                       cwd=repo_root, stderr=subprocess.PIPE).decode()
        if any(not p.startswith("docs/system/derived/") and not p.endswith("/verification.json")
               for p in diff.splitlines()):
            return full("stale dependency index")
        reasons = {}
        for path in sorted(changed_files):
            if path.startswith("docs/system/derived/") or path.endswith("/verification.json"):
                continue
            tests = resolve_test_targets(repo_root, {path})
            if not tests:
                return full(f"no safe test mapping for {path}")
            for test in tests:
                reasons.setdefault(test, []).append(f"changed input or reverse dependency: {path}")
    except (ValueError, AttributeError, TypeError, KeyError, OSError, subprocess.CalledProcessError):
        return full("missing or unreadable dependency index")
    if not reasons:
        return full("no selected tests")
    return {"tests": sorted(reasons), "full": False, "reasons": reasons}


def _measure(cmd, root):
    with tempfile.TemporaryDirectory() as folder:
        report = Path(folder) / "results.xml"
        start = time.perf_counter()
        result = subprocess.run([*cmd, f"--junitxml={report}"], cwd=root)
        elapsed = time.perf_counter() - start
        try:
            cases = ET.parse(report).findall(".//testcase")
            failures = {f"{c.get('classname')}::{c.get('name')}" for c in cases
                        if c.find("failure") is not None or c.find("error") is not None}
        except (OSError, ET.ParseError):
            failures = None
        return result.returncode, elapsed, failures


def _filter_pytest_args(args: list[str]) -> list[str]:
    import importlib.util

    has_xdist = importlib.util.find_spec("xdist") is not None
    def worker_count(value: str) -> bool:
        return value in ("auto", "logical") or value.isdigit()

    out: list[str] = []
    idx = 0
    while idx < len(args):
        arg = args[idx]
        if arg == "--all":
            idx += 1
            continue
        if not has_xdist:
            if arg in ("-n", "--numprocesses"):
                # Consume a worker count only when the next token is a value;
                # a following option or target belongs to pytest as-is.
                if idx + 1 < len(args) and worker_count(args[idx + 1]):
                    idx += 2
                else:
                    idx += 1
                continue
            if arg.startswith(("-n=", "--numprocesses=")) or (
                arg.startswith("-n") and worker_count(arg[2:])
            ):
                idx += 1
                continue
        out.append(arg)
        idx += 1
    return out


_VALUE_OPTIONS = frozenset({"-n", "--numprocesses", "-k", "-m", "-c", "-o", "--rootdir", "--maxfail", "--tb"})


def _has_explicit_targets(args: list[str]) -> bool:
    skip_next = False
    for arg in args:
        if skip_next:
            skip_next = False
            continue
        if arg in _VALUE_OPTIONS:
            skip_next = True
            continue
        if arg.startswith("-"):
            continue
        return True
    return False


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    args = sys.argv[1:]

    compare = "--compare" in args
    args = [a for a in args if a != "--compare"]
    force_all = "--all" in args
    filtered_args = _filter_pytest_args(args)
    explicit_targets = _has_explicit_targets(filtered_args)

    if force_all or explicit_targets:
        targets = []
    else:
        changed = get_changed_files(repo_root)
        plan = plan_test_targets(repo_root, changed)
        targets = plan["tests"] if not plan["full"] else []

    pytest_cmd = [sys.executable, "-m", "pytest", "-q"] + filtered_args

    junit = os.environ.pop("FORGE_JUNIT_XML", None)
    if junit and force_all and not explicit_targets:
        pytest_cmd.append("--junitxml=" + junit)

    if targets:
        print(f"Targeted tests ({len(targets)} files): {', '.join(targets)}")
        for test in targets:
            print(f"  {test}: {'; '.join(plan['reasons'].get(test, []))}")
        pytest_cmd.extend(targets)
    elif explicit_targets:
        print("Running explicit test target(s).")
    else:
        reason = "--all requested" if force_all else plan["reason"]
        print(f"Running full test suite: {reason}.")
    if not compare or force_all or explicit_targets:
        return subprocess.run(pytest_cmd, cwd=repo_root).returncode
    selected, duration, failures = _measure(pytest_cmd, repo_root)
    control, full_time, full_failures = _measure(
        [sys.executable, "-m", "pytest", "-q", *filtered_args], repo_root)
    missed = None if failures is None or full_failures is None else sorted(full_failures - failures)
    print(json.dumps(dict(selected_seconds=duration, full_seconds=full_time,
                          selected_exit=selected, full_exit=control, missed_failures=missed)))
    return selected or control or int(missed is None)


if __name__ == "__main__":
    sys.exit(main())
