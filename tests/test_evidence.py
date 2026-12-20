"""Tests for forge.evidence: parsing test targets, formatting commands, running tests."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from forge.evidence import (
    EvidenceResult,
    build_test_command,
    evaluate_claim_evidence,
    get_test_command,
    parse_test_target,
    run_evidence_test,
)
from forge.store import Claim


def test_parse_test_target():
    assert parse_test_target("test: tests/foo.py::test_bar") == "tests/foo.py::test_bar"
    assert parse_test_target("test:tests/foo.py::test_bar") == "tests/foo.py::test_bar"
    assert parse_test_target('test: "tests/foo.py::test_bar"') == "tests/foo.py::test_bar"
    assert parse_test_target("test: 'tests/foo.py::test_bar'") == "tests/foo.py::test_bar"
    assert parse_test_target("adr: ADR-0001") is None
    assert parse_test_target("rfc: 1234") is None
    assert parse_test_target("test:") is None
    assert parse_test_target("   ") is None


def test_build_test_command():
    # Pytest runner
    pytest_cmd = f'"{sys.executable}" -m pytest -q'
    target = "tests/test_spec.py::test_bullets"
    assert build_test_command(pytest_cmd, target) == f"{pytest_cmd} {target}"

    # Vitest runner with :: syntax
    vitest_cmd = "pnpm exec vitest run"
    v_target = "tools/__tests__/foo.test.ts::should work"
    assert build_test_command(vitest_cmd, v_target) == 'pnpm exec vitest run tools/__tests__/foo.test.ts -t "should work"'

    # Generic runner
    generic = "cargo test --"
    assert build_test_command(generic, "my_test") == "cargo test -- my_test"


def test_build_test_command_dotnet_mtp_runs_the_project_and_filters_the_method(repo):
    # A passing C# test used to be reported as failing evidence: the target was
    # appended to `dotnet test --solution X`, which rejects the extra argument.
    repo.write("tests/Foo.Tests/Foo.Tests.csproj", "<Project />\n")
    repo.write("tests/Foo.Tests/Bar/BarTests.cs", "class BarTests {}\n")
    cmd = build_test_command(
        "dotnet test --solution App.slnx -c Release",
        "tests/Foo.Tests/Bar/BarTests.cs::Rounds_Down",
        repo.root,
    )
    assert cmd == 'dotnet test --project "tests/Foo.Tests" -c Release --filter-method "*.Rounds_Down"'


def test_build_test_command_dotnet_mtp_from_global_json(repo):
    repo.write("global.json", '{"test": {"runner": "Microsoft.Testing.Platform"}}\n')
    repo.write("tests/Foo.Tests/Foo.Tests.csproj", "<Project />\n")
    cmd = build_test_command("dotnet test", "tests/Foo.Tests/BarTests.cs::Works", repo.root)
    assert cmd == 'dotnet test --project "tests/Foo.Tests" --filter-method "*.Works"'


def test_build_test_command_dotnet_vstest_uses_filter(repo):
    repo.write("tests/Foo.Tests/Foo.Tests.csproj", "<Project />\n")
    cmd = build_test_command("dotnet test App.sln -c Release", "tests/Foo.Tests/BarTests.cs::Works", repo.root)
    assert cmd == 'dotnet test "tests/Foo.Tests" -c Release --filter "FullyQualifiedName~Works"'


def test_build_test_command_dotnet_without_a_method_runs_the_whole_project(repo):
    repo.write("tests/Foo.Tests/Foo.Tests.csproj", "<Project />\n")
    cmd = build_test_command("dotnet test --solution App.slnx", "tests/Foo.Tests/BarTests.cs", repo.root)
    assert cmd == 'dotnet test --project "tests/Foo.Tests"'


def test_get_test_command(repo):
    # No config
    assert get_test_command(repo.root) is None

    # Config with test command
    repo.write(".forge/config.yaml", "commands:\n  test: pytest -q\n")
    assert get_test_command(repo.root) == "pytest -q"

    # Config with none
    repo.write(".forge/config.yaml", "commands:\n  test: none\n")
    assert get_test_command(repo.root) is None


def test_run_evidence_test_pass(repo):
    repo.write(
        "test_sample.py",
        "def test_ok():\n    assert 1 + 1 == 2\n",
    )
    cmd = f'"{sys.executable}" -m pytest -q'
    result = run_evidence_test(repo.root, "test_sample.py::test_ok", base_cmd=cmd)
    assert result.status == "pass"
    assert result.exit_code == 0
    assert result.duration_s >= 0.0
    assert not result.failures


def test_run_evidence_test_fail(repo):
    repo.write(
        "test_sample.py",
        "def test_broken():\n    assert 1 == 2, 'math broke'\n",
    )
    cmd = f'"{sys.executable}" -m pytest -q'
    result = run_evidence_test(repo.root, "test_sample.py::test_broken", base_cmd=cmd)
    assert result.status == "fail"
    assert result.exit_code != 0
    assert any("math broke" in line for line in result.failures)


def test_run_evidence_unavailable_when_no_runner(repo):
    result = run_evidence_test(repo.root, "tests/foo.py::test_bar", base_cmd=None)
    assert result.status == "unavailable"
    assert "no test command" in result.reason


def test_evaluate_claim_evidence(repo):
    repo.write(
        "test_sample.py",
        "def test_one():\n    pass\n",
    )
    cmd = f'"{sys.executable}" -m pytest -q'
    claim = Claim(
        id="PIT-example",
        kind="pitfall",
        file="docs/system/pitfalls.md",
        line=10,
        evidence=[
            "test: test_sample.py::test_one",
            "adr: ADR-0001",
        ],
    )
    results = evaluate_claim_evidence(repo.root, claim, base_cmd=cmd)
    assert len(results) == 1
    assert results[0].target == "test_sample.py::test_one"
    assert results[0].status == "pass"


@pytest.fixture
def runner_module():
    import importlib.util

    runner_path = Path(__file__).resolve().parent.parent / "scripts" / "test_runner.py"
    spec = importlib.util.spec_from_file_location("test_runner_mod", runner_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_test_runner_explicit_target_does_not_expand_git_diff(runner_module):
    mod = runner_module

    captured_cmd: list[str] = []

    def fake_run(cmd, cwd=None):
        captured_cmd.extend(cmd)
        return type("Result", (), {"returncode": 0})()

    original_run = mod.subprocess.run
    mod.subprocess.run = fake_run
    old_argv = sys.argv
    try:
        sys.argv = ["test_runner.py", "-n", "auto", "tests/test_spec.py::test_markdown_bullets_are_not_diff_markers"]
        assert mod.main() == 0
    finally:
        sys.argv = old_argv
        mod.subprocess.run = original_run

    assert captured_cmd[-1] == "tests/test_spec.py::test_markdown_bullets_are_not_diff_markers"
    assert not any(arg.endswith("test_hooks.py") or arg.endswith("test_cli.py") for arg in captured_cmd)


# @covers REQ-portable-test-runner
@pytest.mark.parametrize("workers", [
    ["-n", "auto"], ["--numprocesses", "2"], ["-n=4"], ["--numprocesses=4"],
    ["-n"], ["-n4"], ["-n", "logical"], ["-nauto"],
])
def test_portable_runner_without_xdist_filters_worker_options(monkeypatch, workers, runner_module):
    test_runner = runner_module

    monkeypatch.setattr("importlib.util.find_spec", lambda name: None)
    args = ["-q", "tests/test_guard.py"]
    assert test_runner._filter_pytest_args(workers + args) == args
    assert test_runner._filter_pytest_args(["-n", args[-1]]) == [args[-1]]


# @covers REQ-portable-test-runner
def test_portable_runner_with_xdist_keeps_worker_options(monkeypatch, runner_module):
    test_runner = runner_module

    monkeypatch.setattr("importlib.util.find_spec", lambda name: object())
    args = ["-n", "auto", "--numprocesses=3", "tests/test_guard.py"]
    assert test_runner._filter_pytest_args(args) == args


# @covers REQ-portable-test-runner
@pytest.mark.parametrize("args,full", [([], False), (["--all"], True)])
def test_portable_runner_fast_targets_and_all_select_full_suite(monkeypatch, args, full, runner_module):
    test_runner = runner_module

    captured = []
    monkeypatch.setattr(test_runner, "get_changed_files", lambda root: {"src/forge/guard.py"})
    monkeypatch.setattr(test_runner, "plan_test_targets", lambda root, changed: {
        "tests": ["tests/test_guard.py"], "full": False, "reasons": {}})
    monkeypatch.setattr(test_runner.subprocess, "run", lambda cmd, cwd=None:
                        captured.append(cmd) or type("Result", (), {"returncode": 0})())
    monkeypatch.setattr(sys, "argv", ["test_runner.py", *args])
    assert test_runner.main() == 0
    command = captured[0]
    assert ("tests/test_guard.py" not in command) is full
    assert "--all" not in command


# @covers REQ-portable-python-command
def test_portable_python_project_venv_and_arguments(tmp_path):
    import json
    import venv

    from forge import verify

    repo = tmp_path / "project with spaces"
    repo.mkdir()
    venv.EnvBuilder(with_pip=False).create(repo / ".venv")
    (repo / "print args.py").write_text(
        "import json, sys, pathlib\n"
        "pathlib.Path('result.json').write_text(json.dumps([sys.prefix, *sys.argv[1:]]))\n",
        encoding="utf-8",
    )
    cmd = '{python} "print args.py" "a b" "x&y" "" "{python}"'
    result = verify._run(repo, "tests", cmd, timeout=15)
    assert result["status"] == "pass", result
    assert result["cmd"] == cmd
    prefix, *args = json.loads((repo / "result.json").read_text())
    assert Path(prefix).samefile(repo / ".venv")
    assert args == ["a b", "x&y", "", "{python}"]


# @covers REQ-portable-python-command
def test_portable_python_fallback_exit_and_timeout(tmp_path):
    from forge import verify

    result = verify._run(tmp_path, "tests", '{python} -c "raise SystemExit(9)"', timeout=10)
    assert result["status"] == "fail" and result["exit"] == 9
    timeout = verify._run(tmp_path, "tests", '{python} -c "import time; time.sleep(5)"', timeout=1)
    assert timeout["status"] == "unavailable"
    assert "timed out" in timeout["reason"]


# @covers REQ-portable-python-command
def test_portable_python_evidence_literal_target(repo):
    import json

    repo.write("check.py", "import sys,json,pathlib\n"
               "pathlib.Path('target.json').write_text(json.dumps(sys.argv[1:]))\n")
    target = "tests/a b.py::test_args[x & y]"
    result = run_evidence_test(repo.root, target, base_cmd="{python} check.py")
    assert result.status == "pass", result
    assert json.loads((repo.root / "target.json").read_text()) == [target]


# @covers REQ-portable-python-command
def test_portable_python_invalid_and_legacy(tmp_path):
    from forge import verify

    broken = '{python} "unfinished'
    assert verify.resolve_command(tmp_path, broken)
    assert verify._run(tmp_path, "tests", broken, 10)["status"] == "unavailable"
    assert run_evidence_test(tmp_path, "test.py", base_cmd=broken).status == "unavailable"
    assert verify.resolve_command(tmp_path, "{python} -V") is None
    legacy = f'"{sys.executable}" -c "import sys; print(sys.argv[1])" {{python}} > legacy.txt'
    assert verify._run(tmp_path, "tests", legacy, 10)["status"] == "pass"
    assert (tmp_path / "legacy.txt").read_text().strip() == "{python}"
