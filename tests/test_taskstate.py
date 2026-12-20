"""Task execution checkpoints remain separate from tasks.md completion."""

import pytest

from forge.change import Change
from forge import taskstate


def item(repo) -> Change:
    root = repo.root / "changes/0001-demo"
    root.mkdir(parents=True)
    (root / "tasks.md").write_text(
        "## Tasks\n\n"
        "- [ ] Add API [REQ-api-1] [scope: src/api.py] [budget: 3]\n"
        "- [ ] Add UI [REQ-ui-1] [scope: src/ui.py] [budget: 2]\n",
        encoding="utf-8",
    )
    return Change(1, "demo", root, repo.root)


# @covers REQ-task-state
def test_list_tasks_has_stable_ids_and_parsed_metadata(repo):
    change = item(repo)
    first = taskstate.list_tasks(change)
    second = taskstate.list_tasks(change)
    assert first == second
    assert first[0] == {
        "number": 1, "id": first[0]["id"], "state": "ready", "stage": "ready",
        "text": "Add API [REQ-api-1] [scope: src/api.py] [budget: 3]",
        "requirements": ["REQ-api-1"], "scope": ["src/api.py"], "budget": 3,
    }
    assert first[0]["id"]


# @covers REQ-task-state
def test_transitions_require_ordered_evidence_and_tick_only_after_review(repo):
    change = item(repo)
    with pytest.raises(ValueError):
        taskstate.transition(change, 1, "done")
    taskstate.transition(change, 1, "start")
    taskstate.transition(change, 1, "red", evidence="pytest: failed as expected")
    with pytest.raises(ValueError):
        taskstate.transition(change, 1, "done")
    taskstate.transition(change, 1, "review", evidence="pytest -q: passed")
    done = taskstate.transition(change, 1, "done", evidence="reviewed")
    assert done["state"] == "done"
    assert change.tasks()[0][0] is True


# @covers REQ-task-resume
def test_recovery_assesses_checkpoint_and_detects_task_reordering(repo):
    change = item(repo)
    taskstate.transition(change, 1, "start")
    taskstate.transition(change, 1, "red", evidence="failing test")
    recovered = taskstate.recovery(change)
    assert recovered["task"] == 1
    assert recovered["action"] == "resume"
    assert recovered["valid"] is True
    tasks = change.root / "tasks.md"
    tasks.write_text(tasks.read_text(encoding="utf-8").replace("Add API", "New API"), encoding="utf-8")
    assert taskstate.recovery(change)["valid"] is False


# @covers REQ-task-state
def test_linked_worktree_cannot_acquire_an_owned_task(repo, tmp_path):
    change = item(repo)
    repo.commit("add tasks")
    taskstate.transition(change, 1, "start")
    wt = tmp_path / "linked"
    repo._git("worktree", "add", "-b", "task-copy", str(wt))
    other = Change(1, "demo", wt / "changes/0001-demo", wt)
    with pytest.raises(ValueError, match="another worktree"):
        taskstate.transition(other, 1, "start")


# @covers REQ-task-resume
def test_recovery_invalidates_base_branch_tests_and_corrupt_state(repo):
    change = item(repo)
    repo.commit("add tasks")
    taskstate.transition(change, 1, "start")
    taskstate.transition(change, 1, "red", evidence="test failed", error="stale input")
    assert taskstate.recovery(change)["valid"] is True
    repo._git("checkout", "-b", "other")
    assert taskstate.recovery(change)["valid"] is False
    (repo.root / "tests").mkdir()
    (repo.root / "tests/test_api.py").write_text("# changed\n", encoding="utf-8")
    assert taskstate.recovery(change)["valid"] is False
    path, _ = taskstate._paths(change)
    path.write_text("{broken", encoding="utf-8")
    assert taskstate.recovery(change)["valid"] is False


# @covers REQ-task-state
def test_no_second_active_or_silent_reorder(repo):
    change = item(repo)
    taskstate.transition(change, 1, "start")
    with pytest.raises(ValueError):
        taskstate.transition(change, 2, "start")
    path = change.root / "tasks.md"
    lines = path.read_text().splitlines()
    path.write_text("\n".join(lines[:2] + lines[2:][::-1]))
    assert not taskstate.recovery(change)["valid"]
    with pytest.raises(ValueError):
        taskstate.transition(change, 2, "review", evidence="passed")


# @covers REQ-task-resume
def test_read_only_and_red_error(repo):
    change = item(repo)
    taskstate.list_tasks(change)
    taskstate.recovery(change)
    assert not (repo.root / ".git/forge/tasks.lock").exists()
    taskstate.transition(change, 1, "start")
    taskstate.transition(change, 1, "red", evidence="failing assertion")
    assert taskstate.recovery(change)["last_error"] == "failing assertion"
