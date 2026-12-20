"""Cross-command tests of the local orchestration surface."""
import json

import pytest

from forge import change
from forge.cli import main


@pytest.fixture
def project(repo, capsys):
    repo.commit("base")
    repo._git("switch", "-c", "topic")
    assert main(["init", "--repo", str(repo.root)]) == 0
    repo.commit("bootstrap")
    capsys.readouterr()
    return repo


def call(repo, capture, *args, code=0):
    assert main([*args, "--json", "--repo", str(repo.root)]) == code
    return json.loads(capture.readouterr().out)


# @covers REQ-next-action
def test_no_implicit_choice(project, capsys):
    assert call(project, capsys, "next")["action"] == "create_change"
    for title in ("one", "two"):
        change.new_change(project.root, title, track="B")
    assert call(project, capsys, "next")["action"] == "select_change"
    before = project._git("status", "--porcelain", "-uall")
    args = ("next", "--change", "1")
    result = call(project, capsys, *args)
    assert result["action"] == "write_proposal"
    assert result == call(project, capsys, *args)
    assert project._git("status", "--porcelain", "-uall") == before


def planned(repo):
    item = change.new_change(repo.root, "one", track="B")
    repo.write(f"{item.relative}/proposal.md", "Scoped change")
    return item


# @covers REQ-next-action
def test_cli_progression_and_scope(project, capsys):
    item = planned(project)
    assert call(project, capsys, "next")["action"] == "write_spec"
    item.meta["skip_spec"] = "existing contract"
    item.write_meta()
    project.write(f"{item.relative}/tasks.md",
                  "- [ ] First (REQ-demo) [scope: a.py]\n- [ ] Second (REQ-demo) [scope: b.py]\n")
    args = ("--change", "1", "--task", "1")
    call(project, capsys, "task", "start", *args)
    assert main(["guard", "--change", "1", "--task", "2", "--paths", "b.py",
                 "--repo", str(project.root)]) != 0
    capsys.readouterr()
    call(project, capsys, "task", "red", *args, "--evidence", "pytest failed")
    assert call(project, capsys, "next")["action"] == "fix_test"
    call(project, capsys, "task", "block", *args, "--error", "approval needed")
    assert call(project, capsys, "next")["action"] == "wait"
    assert call(project, capsys, "resume")["next"]["action"] == "wait"


# @covers REQ-next-action
def test_stale_pass_is_not_approval(project, capsys):
    item = planned(project)
    item.meta.update(skip_spec="existing contract", skip_evidence="no surface")
    item.write_meta()
    project.write(f"{item.relative}/tasks.md", "- [x] Done (REQ-demo) [scope: a.py]\n")
    project.write(f"{item.relative}/verification.json", '{"verdict":"pass"}')
    result = call(project, capsys, "next")
    assert result["action"] == "verify" and result["blockers"]


# @covers REQ-next-action
def test_changed_review_input_requires_rerun(project, capsys):
    item = planned(project)
    item.meta["skip_spec"] = "existing contract"
    item.write_meta()
    project.write(f"{item.relative}/tasks.md", "- [ ] First (REQ-demo) [scope: a.py]\n")
    args = ("--change", "1", "--task", "1")
    call(project, capsys, "task", "start", *args)
    call(project, capsys, "task", "review", *args, "--evidence", "tests passed")
    project.write("a.py", "changed = True")
    assert call(project, capsys, "next")["action"] == "rerun_tests"
    call(project, capsys, "task", "done", *args, "--evidence", "ok", code=2)
    assert not item.tasks()[0][0]
