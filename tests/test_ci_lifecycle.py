"""Contracts for CI wiring and negative lifecycle assertions."""

import importlib.util
import io
import json
from pathlib import Path
import sys

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]


# @covers REQ-ci-lifecycle
def test_lifecycle_runs_and_saves_a_log_in_each_matrix_cell():
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
    job = workflow["jobs"]["test"]
    matrix = job["strategy"]["matrix"]
    assert {"ubuntu-latest", "windows-latest"} <= set(matrix["os"])
    assert {"3.11", "3.12"} <= set(matrix["python-version"])
    steps = job["steps"]
    probe, = [s for s in steps if "scripts/ci_lifecycle.py" in s.get("run", "")]
    upload, = [s for s in steps if s.get("uses", "").startswith("actions/upload-artifact@")
               and "lifecycle" in s["with"]["name"]]
    assert steps.index(probe) < steps.index(upload)
    assert upload["if"] == "always()"
    assert "matrix.os" in upload["with"]["name"]
    assert "matrix.python-version" in upload["with"]["name"]
    assert upload["with"]["path"] in probe["run"]
    assert upload["with"]["if-no-files-found"] == "error"


@pytest.fixture
def probe():
    spec = importlib.util.spec_from_file_location("probe", ROOT / "scripts/ci_lifecycle.py")
    probe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probe)
    return probe


# @covers REQ-ci-lifecycle
def test_lifecycle_rejects_the_wrong_blocker_and_logs_it(tmp_path, probe):
    log = io.StringIO()
    with pytest.raises(RuntimeError, match="stale"):
        probe.run(tmp_path, log, sys.executable, "-c", "raise SystemExit('configuration error')",
                  expected=1, contains="stale")
    assert "configuration error" in log.getvalue()
    assert "exit 1" in log.getvalue()


# @covers REQ-ci-lifecycle
def test_lifecycle_rejects_a_green_report_without_test_execution(probe, tmp_path, monkeypatch):
    def fake_run(repo, log, *args, **kwargs):
        if args[:2] == ("git", "branch") and "--show-current" in args:
            return "change/0002-greeting" if (repo / "sync").exists() else "main"
        if "greeting" in args:
            (repo / "sync").touch()
        if "verify" in args:
            return json.dumps({"mode": "fast", "gates": {"tests": {"status": "pass"}}})
        if "archive" in args:
            raise AssertionError("accepted a pass without running the fixture")
        return ""

    monkeypatch.setattr(probe, "run", fake_run)
    with pytest.raises(RuntimeError, match="did not execute"):
        probe.exercise(tmp_path, io.StringIO())
