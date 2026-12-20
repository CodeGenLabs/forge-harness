import sys
from pathlib import Path
import pytest
from forge import change, workers


def fixture(repo):
    item = change.new_change(repo.root, "wave")
    repo.write(f"{item.relative}/tasks.md", "- [ ] A [scope: a.py] [budget: 1]\n- [ ] B [scope: b.py] [budget: 2]\n")
    repo.commit("base")
    return item


# @covers REQ-controlled-workers
def test_opt_in_and_isolated_integration(repo):
    item = fixture(repo)
    with pytest.raises(ValueError, match="parallel"):
        workers.run(item, [], [])
    cmd = [sys.executable, "-c", "import os,pathlib;pathlib.Path('a.py' if os.environ['FORGE_TASK']=='1' else 'b.py').write_text('x')"]
    head = repo.head
    result = workers.run(item, cmd, [sys.executable, "-c", "import os;assert os.path.isfile('a.py') and os.path.isfile('b.py')"],
                         parallel=True, host_allowed=True)
    assert result["status"] == "tested" and repo.head == head
    assert not (repo.root / "a.py").exists()
    assert len(result["workers"]) == 2


# @covers REQ-controlled-workers
@pytest.mark.parametrize("script", ["raise SystemExit(3)", "open('extra','w').close()"])
def test_failure_preserves_worker(repo, script):
    item = fixture(repo)
    result = workers.run(item, [sys.executable, "-c", script], ["unused"], parallel=True, host_allowed=True)
    assert result["status"] == "blocked"
    assert all(Path(w["path"]).is_dir() for w in result["workers"])
    assert not (repo.root / "extra").exists()


# @covers REQ-controlled-workers
def test_changed_base_refuses_integration(repo, monkeypatch):
    item = fixture(repo)
    monkeypatch.setattr(workers, "_clean", lambda root, base, calls=iter([True, False]): next(calls))
    cmd = [sys.executable, "-c", "import os,pathlib;pathlib.Path('a.py' if os.environ['FORGE_TASK']=='1' else 'b.py').write_text('x')"]
    report = workers.run(item, cmd, ["unused"], parallel=True, host_allowed=True)
    assert report["status"] == "blocked" and "base" in report["reason"]
    assert "integration" not in report


# @covers REQ-controlled-workers
def test_worker_may_not_commit_on_an_attached_branch(repo):
    item = fixture(repo)
    script = ("import os,subprocess,pathlib; key=os.environ['FORGE_TASK']; "
              "subprocess.run(['git','switch','-c','unexpected'+key],check=True); "
              "pathlib.Path('a.py' if key=='1' else 'b.py').write_text('x')")
    report = workers.run(item, [sys.executable, "-c", script], [sys.executable, "-c", "pass"],
                         parallel=True, host_allowed=True)
    assert report["status"] == "blocked"
    assert "integration" not in report
