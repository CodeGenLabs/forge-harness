"""Run a specific pytest node and bind a RED/GREEN proof to its test bytes."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


from .change import Change

__all__ = ["run", "records"]

_NODE = re.compile(r"(?P<path>[A-Za-z0-9_./\\-]+\.py)::(?P<test>[A-Za-z_][A-Za-z0-9_]*)\Z")
_REQ = re.compile(r"REQ-[A-Za-z0-9][A-Za-z0-9_-]*\Z")


def _node_path(item: Change, node: str) -> tuple[str, Path]:
    if not isinstance(node, str) or node.startswith("-") or any(c in node for c in ";&|`$<>\n\r"):
        raise ValueError("node must be a pytest path::test_name, not an option or command")
    match = _NODE.fullmatch(node)
    if not match:
        raise ValueError("node must have the form tests/test_file.py::test_name")
    path = Path(match.group("path").replace("\\", "/"))
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("node path must stay inside the repository")
    target = (item.repo / path).resolve()
    try:
        target.relative_to(item.repo.resolve())
    except ValueError as exc:
        raise ValueError("node path must stay inside the repository") from exc
    return f"{path.as_posix()}::{match.group('test')}", target


def _digest(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _path(item: Change) -> Path:
    return item.root / "quality" / "tdd.json"


def _load(item: Change) -> list[dict]:
    try:
        value = json.loads(_path(item).read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError):
        return []


def records(item: Change) -> list[dict]:
    entries = _load(item)
    latest_red = {}
    tasks = item.tasks()
    for row in entries:
        row["valid"] = False
        node, path = _node_path(item, row["node"])
        number = row["task"]
        key = (row["req"], number, node)
        if row["phase"] == "red":
            latest_red[key] = row
        elif row["phase"] == "green":
            red = latest_red.get(key)
            row["valid"] = bool(red and row["status"] == "pass" and red["status"] == "assertion"
                                and 0 < number <= len(tasks) and row["test_digest"]
                                and red["task_digest"] == row["task_digest"] == _task_hash(tasks[number-1])
                                and red["test_digest"] == row["test_digest"] == _digest(path))
            if not row["valid"] and row["status"] == "pass":
                row["reason"] = "missing paired RED or inputs changed"
    return entries


def _task_hash(task):
    return hashlib.sha256(task[1].encode("utf8")).hexdigest()


def _save(item: Change, data: list[dict]) -> None:
    target = _path(item)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".tdd-", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            f.write("\n")
        Path(name).replace(target)
    finally:
        Path(name).unlink(missing_ok=True)


def run(item: Change, number: int, req: str, node: str, phase: str) -> dict:
    if type(number) is not int or number < 1:
        raise ValueError("task number must be positive")
    if not _REQ.fullmatch(req or ""):
        raise ValueError("requirement must be a REQ identifier")
    if phase not in {"red", "green"}:
        raise ValueError("phase must be red or green")
    task_rows = item.tasks()
    if number > len(task_rows):
        raise ValueError("task number does not exist")
    if req not in re.findall(r"\bREQ-[A-Za-z0-9_-]+", task_rows[number-1][1]):
        raise ValueError("requirement does not belong to the selected task")
    node, test_path = _node_path(item, node)
    digest = _digest(test_path)
    command = ["python", "-m", "pytest", "-q", node]
    code = None
    status, reason = "unknown", "test file does not exist"
    if digest:
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "result.json"
            try:
                result = subprocess.run(
                    [sys.executable, "-c", _PROBE, node, str(report)], cwd=item.repo,
                    env={**os.environ, "PYTHONPYCACHEPREFIX": tmp, "PYTEST_ADDOPTS": ""},
                    capture_output=True, timeout=120)
                code = result.returncode
                if report.is_file():
                    status, reason = json.loads(report.read_text(encoding="utf8"))
                else:
                    status, reason = "error", "pytest unavailable or report missing"
                if digest != _digest(test_path):
                    status, reason = "unknown", "test changed during execution"
            except (OSError, subprocess.SubprocessError) as exc:
                status, reason = "error", str(exc)
    entry = dict(req=req, task=number, node=node, phase=phase, status=status, valid=False,
                 reason=reason, command=command, test_path=node.split("::")[0],
                 test_digest=digest, task_digest=_task_hash(task_rows[number-1]), exit=code)
    data = _load(item)
    data.append(entry)
    _save(item, data)
    return records(item)[-1]


# Inspect pytest hook objects inside a child interpreter. A printed assertion,
# a collection exception and a failing fixture must never establish RED.
_PROBE = r"""
import json, sys, pytest
from pathlib import Path
node, destination = sys.argv[1:]
calls, errors = [], []
class Probe:
    def pytest_runtest_makereport(self, item, call):
        if call.when == "call":
            calls.append((item.nodeid, call.excinfo))
        elif call.excinfo:
            errors.append(call.excinfo.typename)
    def pytest_collectreport(self, report):
        if report.failed:
            errors.append("collection failure")
    def pytest_runtest_logreport(self, report):
        if report.skipped or hasattr(report, "wasxfail"):
            errors.append("skipped")
rc = pytest.main(["-q", "--rootdir=.", "--", node], plugins=[Probe()])
if "skipped" in errors:
    status, reason = "skipped", "pytest skipped or expected failure"
elif errors:
    status, reason = "error", ", ".join(errors)
elif len(calls) != 1 or calls[0][0] != node:
    status, reason = "unknown", "requested node was not the single executed test"
elif rc == 0 and not calls[0][1]:
    status, reason = "pass", "pytest node passed"
elif rc == 1 and calls[0][1]:
    exc = calls[0][1]
    status = "assertion" if exc.errisinstance(AssertionError) else "fail"
    reason = exc.typename
else:
    status, reason = "unknown", "inconsistent pytest outcome"
Path(destination).write_text(json.dumps([status, reason]), encoding="utf8")
sys.exit(rc)
"""
