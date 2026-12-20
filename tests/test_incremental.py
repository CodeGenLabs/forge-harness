import importlib.util
import json
import sys
from pathlib import Path

import pytest


@pytest.fixture
def runner():
    path = Path(__file__).resolve().parents[1] / "scripts/test_runner.py"
    spec = importlib.util.spec_from_file_location("incremental_runner", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


# @covers REQ-incremental-tests
def test_incremental_shared_dependency_closure_explains_selection(tmp_path, runner):
    (tmp_path / "tests").mkdir()
    for name in ("test_a.py", "test_b.py", "test_other.py"):
        (tmp_path / "tests" / name).write_text("def test_ok(): pass\n", encoding="utf-8")
    derived = tmp_path / "docs/system/derived"
    derived.mkdir(parents=True)
    (derived / "deps.json").write_text(json.dumps({"data": {"reverse": {
        "src/shared.py": ["src/one.py", "src/two.py"],
        "src/one.py": ["tests/test_a.py"],
        "src/two.py": ["tests/test_b.py"],
    }}}), encoding="utf-8")

    result = runner.resolve_test_targets(tmp_path, {"src/shared.py"})

    assert result == ["tests/test_a.py", "tests/test_b.py"]


# @covers REQ-incremental-tests
@pytest.mark.parametrize("bad_index", ["{", '{"data":{}}'])
def test_incremental_stale_or_missing_index_falls_back_full(tmp_path, runner, bad_index):
    (tmp_path / "docs/system/derived").mkdir(parents=True)
    (tmp_path / "docs/system/derived/deps.json").write_text(bad_index, encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_a.py").write_text("pass\n", encoding="utf-8")
    (tmp_path / "tests/test_b.py").write_text("pass\n", encoding="utf-8")

    plan = runner.plan_test_targets(tmp_path, {"src/changed.py"})

    assert plan["full"] is True
    assert plan["tests"] == ["tests/test_a.py", "tests/test_b.py"]
    assert plan["reasons"]


# @covers REQ-incremental-tests
def test_incremental_compare_runs_selected_and_control_and_reports_missed_failure(tmp_path, runner, monkeypatch, capsys):
    monkeypatch.setattr(runner, "get_changed_files", lambda root: {"src/a.py"})
    monkeypatch.setattr(runner, "plan_test_targets", lambda root, changed: {
        "tests": ["tests/test_a.py"], "reasons": {}, "full": False})
    runs = iter([(1, 1.0, {"a"}), (1, 2.0, {"a", "b"})])
    monkeypatch.setattr(runner, "_measure", lambda cmd, root: next(runs))
    monkeypatch.setattr(sys, "argv", ["test_runner.py", "--compare"])
    assert runner.main() == 1
    assert '"missed_failures": ["b"]' in capsys.readouterr().out


# @covers REQ-incremental-tests
def test_fallback_for_stale_config_deletion_and_rename(repo, runner):
    repo.write("src/shared.py", "x=1")
    repo.write("tests/test_app.py", "def test_ok(): pass")
    base = repo.commit("base")
    repo.write("docs/system/derived/deps.json", json.dumps({"generated_from_commit": base,
               "data": {"edges": {"tests/test_app.py": ["src/shared.py"]}}}))
    assert not runner.plan_test_targets(repo.root, {"src/shared.py"})["full"]
    repo.write("pytest.ini", "[pytest]")
    assert runner.plan_test_targets(repo.root, {"pytest.ini"})["full"]
    repo.move("src/shared.py", "src/new.py")
    assert "src/shared.py" in runner.get_changed_files(repo.root)
    assert runner.plan_test_targets(repo.root, {"src/shared.py"})["full"]
    repo.commit("renamed")
    assert runner.plan_test_targets(repo.root, {"src/new.py"})["full"]
