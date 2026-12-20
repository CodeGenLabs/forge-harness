"""Pre-execution command safety and task file-scope guard checks."""

from __future__ import annotations

import json
from datetime import date

import pytest

from forge import change
from forge.cli import main

TODAY = date(2026, 9, 11)


# @covers REQ-guard-command-safety
@pytest.mark.parametrize(
    "cmd",
    [
        "git reset --hard HEAD~1",
        "git push origin main --force",
        "git push -f origin main",
        "git clean -fd",
        "rm -rf /",
        "rm -rf .",
        "rm -rf docs/system",
    ],
)
def test_destructive_git_and_fs_commands_are_blocked(repo, capsys, cmd):
    main(["init", "--repo", str(repo.root)])
    capsys.readouterr()
    code = main(["guard", "--repo", str(repo.root), "--cmd", cmd, "--json"])
    assert code == 1
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is False
    assert any(i["code"] == "guard.destructive_command" for i in out["issues"])


# @covers REQ-guard-command-safety
@pytest.mark.parametrize(
    "cmd",
    [
        "pytest -q tests/test_cli.py",
        "git status",
        "git push --force-with-lease origin feature",
        "git checkout -b change/0001-test",
    ],
)
def test_safe_commands_pass(repo, capsys, cmd):
    main(["init", "--repo", str(repo.root)])
    capsys.readouterr()
    code = main(["guard", "--repo", str(repo.root), "--cmd", cmd, "--json"])
    assert code == 0
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True
    assert out["issues"] == []


# @covers REQ-guard-command-safety
def test_commit_on_protected_main_branch_is_blocked(repo, capsys):
    main(["init", "--repo", str(repo.root)])
    capsys.readouterr()
    cfg = repo.root / ".forge/config.yaml"
    cfg.write_text(
        cfg.read_text(encoding="utf-8") + "\nprotect_main: true\n",
        encoding="utf-8",
    )
    repo.commit("enable protect_main")

    code = main(["guard", "--repo", str(repo.root), "--cmd", 'git commit -m "direct"', "--json"])
    assert code == 1
    out = json.loads(capsys.readouterr().out)
    assert any(i["code"] == "guard.protected_branch" for i in out["issues"])

    # Switching to a change branch permits git commit
    main(["change", "new", "guarded feature", "--track", "B", "--branch", "--repo", str(repo.root)])
    capsys.readouterr()
    code_branch = main(["guard", "--repo", str(repo.root), "--cmd", 'git commit -m "ok"', "--json"])
    assert code_branch == 0


# @covers REQ-guard-task-scope
def test_path_guard_enforces_declared_task_scopes(repo, capsys):
    main(["init", "--repo", str(repo.root)])
    capsys.readouterr()
    item = change.new_change(repo.root, "scoped tasks", track="B", today=TODAY)
    (item.root / "tasks.md").write_text(
        "# Tasks\n\n"
        "- [x] Task 1: Done work [scope: src/forge/old.py]\n"
        "- [ ] Task 2: Active work [scope: src/forge/guard.py, tests/test_guard.py]\n",
        encoding="utf-8",
    )

    # Allowed path inside declared active scope
    code_ok = main([
        "guard", "--repo", str(repo.root), "--change", "1",
        "--paths", "src/forge/guard.py", f"{item.relative}/tasks.md", "--json",
    ])
    assert code_ok == 0
    out_ok = json.loads(capsys.readouterr().out)
    assert out_ok["ok"] is True

    # Out-of-scope path (including completed task's scope and unrelated file)
    code_fail = main([
        "guard", "--repo", str(repo.root), "--change", "1",
        "--paths", "src/forge/store.py", "--json",
    ])
    assert code_fail == 1
    out_fail = json.loads(capsys.readouterr().out)
    assert out_fail["ok"] is False
    assert any(
        i["code"] == "guard.out_of_scope" and i["path"] == "src/forge/store.py"
        for i in out_fail["issues"]
    )


# @covers REQ-guard-task-scope
def test_active_task_independent_worktrees(repo, capsys):
    main(["init", "--repo", str(repo.root)])
    capsys.readouterr()
    item = change.new_change(repo.root, "scoped tasks", track="B", today=TODAY)
    (item.root / "tasks.md").write_text(
        "# Tasks\n\n"
        "- [ ] Task 1 [scope: src/one.py]\n"
        "- [ ] Task 2 [scope: src/two.py]\n",
        encoding="utf-8",
    )
    repo.commit("add scoped tasks")

    second = repo.root.parent / "second"
    repo._git("worktree", "add", "-b", "change/0001-scoped-tasks-second",
              str(second), "HEAD")

    assert main(["guard", "--repo", str(repo.root), "--change", "1",
                 "--task", "1", "--paths", "src/one.py", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True
    assert main(["guard", "--repo", str(repo.root), "--change", "1",
                 "--task", "1", "--paths", "src/two.py", "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["ok"] is False

    assert main(["guard", "--repo", str(second), "--change", "1",
                 "--task", "2", "--paths", "src/two.py", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True
    assert main(["guard", "--repo", str(second), "--change", "1",
                 "--task", "2", "--paths", "src/one.py", "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["ok"] is False

    for root, allowed, denied in [(repo.root, "one", "two"), (second, "two", "one")]:
        args = ["guard", "--repo", str(root), "--change", "1", "--paths"]
        assert main([*args, f"src/{allowed}.py"]) == 0
        assert main([*args, f"src/{denied}.py"]) == 1
    assert repo._git("status", "--porcelain").strip() == ""
    assert repo._git("-C", str(second), "status", "--porcelain").strip() == ""


TASKS = (
    "- [ ] Checkout (REQ-checkout)\n"
    "  [scope: src/checkout/**, .settings/local.json]\n"
    "- [ ] Payment (REQ-payment) [scope: src/payment/**]\n"
)


@pytest.fixture
def scoped(repo):
    item = change.new_change(repo.root, "guard scope", track="B", today=TODAY)
    repo.write(f"{item.relative}/tasks.md", TASKS)
    return item


def _guard(scoped, *args):
    return main(["guard", "--repo", str(scoped.repo), "--change", "1", *args, "--json"])


# @covers REQ-guard-task-scope
def test_active_task_never_unions_scopes(scoped, capsys):
    assert _guard(scoped, "--paths", "src/payment/pay.py") == 1
    assert "--task" in capsys.readouterr().out
    assert _guard(scoped, "--task", "1", "--paths", "src/checkout/a.py") == 0
    capsys.readouterr()
    assert _guard(scoped, "--paths", "src/payment/pay.py") == 1
    assert json.loads(capsys.readouterr().out)["issues"][0]["code"] == "guard.out_of_scope"
    assert _guard(scoped, "--task", "2", "--paths", "src/checkout/a.py") == 1
    assert _guard(scoped, "--paths", "src/checkout/a.py") == 0
    assert _guard(scoped, "--task", "2") == 0
    assert _guard(scoped, "--paths", "src/checkout/a.py") == 1


# @covers REQ-guard-task-scope
@pytest.mark.parametrize("text", ["", "- [ ] missing scope", "- [x] done [scope: **]"])
def test_active_task_missing_scope_blocks_source_only(scoped, text):
    (scoped.root / "tasks.md").write_text(text, encoding="utf-8")
    assert _guard(scoped, "--paths", "src/a.py") == 1
    assert _guard(scoped, "--paths", f"{scoped.relative}/tasks.md") == 0
    assert _guard(scoped, "--paths", f"{scoped.relative}/../../src/a.py") == 1


# @covers REQ-guard-task-scope
def test_active_task_revalidate(scoped):
    assert _guard(scoped, "--task", "1") == 0
    target = scoped.root / "tasks.md"
    for edited in (TASKS.replace("checkout/**", "**"), "- [ ] New [scope: **]\n" + TASKS,
                   TASKS.replace("[ ]", "[x]", 1)):
        target.write_text(edited, encoding="utf-8")
        assert _guard(scoped, "--paths", "src/payment/pay.py") == 1
    assert _guard(scoped, "--task", "1") == 1
    assert _guard(scoped, "--task", "0") == 1
    assert _guard(scoped, "--task", "3") == 1
    assert _guard(scoped, "--task", "2", "--paths", "src/payment/pay.py") == 0


# @covers REQ-guard-task-scope
def test_active_task_canonical_paths(scoped):
    assert _guard(scoped, "--task", "1") == 0
    for path in ("./.settings/local.json", r"src\checkout\ok.py",
                 str(scoped.repo / "src/checkout/a.py")):
        assert _guard(scoped, "--paths", path) == 0, path
    for path in ("settings/local.json", "src/checkout/../payment/pay.py",
                 "../src/checkout/a.py", "src/checkout-other/b.py"):
        assert _guard(scoped, "--paths", path) == 1, path
    (scoped.root / "tasks.md").write_text("- [ ] All [scope: **]", encoding="utf-8")
    assert _guard(scoped, "--task", "1") == 0
    assert _guard(scoped, "--paths", str(scoped.repo.parent / "other.py")) == 1
    assert _guard(scoped, "--paths", "../outside") == 1


# @covers REQ-guard-task-scope
def test_active_task_ambiguous_change(scoped):
    change.new_change(scoped.repo, "second")
    assert main(["guard", "--repo", str(scoped.repo), "--paths", "src/a.py"]) == 1


# @covers REQ-guard-task-scope
def test_active_task_symlink_escape(scoped):
    link = scoped.root / "alias"
    try:
        link.symlink_to(scoped.repo.parent, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("directory symlinks unavailable")
    assert _guard(scoped, "--paths", f"{scoped.relative}/alias/outside.py") == 1


# @covers REQ-guard-task-scope
def test_active_task_corrupt_state_and_rejected_command(scoped):
    assert _guard(scoped, "--task", "1") == 0
    assert _guard(scoped, "--task", "2", "--cmd", "git reset --hard") == 1
    assert _guard(scoped, "--paths", "src/checkout/ok.py") == 0
    state = scoped.repo / ".git/forge/active" / f"{scoped.name}.json"
    state.write_text("broken", encoding="utf-8")
    assert _guard(scoped, "--paths", "src/checkout/ok.py") == 1
    assert _guard(scoped, "--paths", f"{scoped.relative}/spec/guard/spec.md") == 0
    assert _guard(scoped, "--task", "2") == 0
    assert _guard(scoped, "--paths", "src/payment/pay.py") == 0


# @covers REQ-guard-task-scope
def test_active_task_rejects_metadata_and_wrong_drive(scoped):
    (scoped.root / "tasks.md").write_text("- [ ] All [scope: **]", encoding="utf-8")
    for path in (".git/config", r"Z:src\wrong.py", r"src\..\.git\HEAD"):
        assert _guard(scoped, "--paths", path) == 1


# @covers REQ-guard-task-scope
def test_active_task_exact_file_does_not_grant_descendants(scoped):
    assert _guard(scoped, "--task", "1") == 0
    assert _guard(scoped, "--paths", ".settings/local.json/child.py") == 1


# @covers REQ-guard-task-scope
def test_active_task_segment_globs(scoped):
    (scoped.root / "tasks.md").write_text(
        "- [ ] Example [scope: src/*.py, tests/**/test_*.py, assets/]", encoding="utf-8")
    assert _guard(scoped, "--paths", "src/nested/hidden.py") == 1
    assert _guard(scoped, "--paths", "src/file.py", "tests/test_a.py",
                  "tests/sub/test_b.py", "assets/images/file.png") == 0
