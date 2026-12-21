from pathlib import Path
import runpy
import yaml
import pytest

ROOT = Path(__file__).resolve().parents[1]


# @covers REQ-repo-wheel
# @covers REQ-repo-static
# @covers REQ-repo-site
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
