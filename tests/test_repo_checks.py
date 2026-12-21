from pathlib import Path
import runpy
import subprocess
import sys
import yaml
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_repository_commands():
    commands = yaml.safe_load((ROOT / ".forge/config.yaml").read_text(encoding="utf8"))["commands"]
    for gate in ("build", "lint", "typecheck", "ui"):
        assert commands[gate].startswith("{python} ")


# @covers REQ-repo-site
def test_missing_navigation_fails(tmp_path):
    check = runpy.run_path(str(ROOT / "scripts/repo_checks.py"))["check_page"]
    page = tmp_path / "index.html"
    page.write_text("<article><h1>Forge</h1></article>")
    with pytest.raises(ValueError, match="navigation"):
        check(page, tmp_path)


# @covers REQ-repo-wheel
def test_missing_skills_fail():
    check = runpy.run_path(str(ROOT / "scripts/repo_checks.py"))["check_skills"]
    with pytest.raises(ValueError, match="skill"):
        check(set())


# @covers REQ-repo-static
@pytest.mark.parametrize(("gate", "diagnostic"), [("lint", "F821"), ("typecheck", "invalid-assignment")])
def test_diagnostics_reject_invalid_source(tmp_path, gate, diagnostic):
    commands = yaml.safe_load((ROOT / ".forge/config.yaml").read_text(encoding="utf8"))["commands"]
    for name in ("src", "scripts", "tools", "tests"):
        (tmp_path / name).mkdir()
    (tmp_path / "src/broken.py").write_text('count: int = "oops"\nprint(undefined_name)\n')
    args = commands[gate].split()
    result = subprocess.run([sys.executable, *args[1:]], cwd=tmp_path,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    assert result.returncode == 1
    assert diagnostic.encode() in result.stdout, result.stdout

# @covers REQ-release-consistency
def test_release_versions_agree():
    import tomllib
    from forge import __version__

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf8"))["project"]
    config = yaml.safe_load((ROOT / ".forge/config.yaml").read_text(encoding="utf8"))
    assert project["version"] == __version__ == config["kernel_version"]
