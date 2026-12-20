from pathlib import Path

import pytest

from forge import anchor, change, context, derive


# @covers REQ-task-context
def test_context_includes_selected_task_and_reports_budget_overflow(tmp_path):
    repo = tmp_path
    root = repo / "changes/0001-demo"
    root.mkdir(parents=True)
    (root / "tasks.md").write_text(
        "- [ ] Implement greeting (REQ-greet-user) [scope: src/greeting.py]\n",
        encoding="utf-8",
    )
    (repo / "src").mkdir()
    (repo / "src/greeting.py").write_text("def greet(name): return 'Hello ' + name\n", encoding="utf-8")
    item = change.Change(1, "demo", root, repo)

    result = context.build(item, number=1, budget=1)

    assert set(result) == {"items", "omitted", "overflow", "budget", "required_tokens", "used_tokens"}
    assert result["items"]
    assert all({"kind", "source", "text", "tokens"} <= set(entry) for entry in result["items"])
    assert result["overflow"] is True
    assert result["required_tokens"] > result["budget"]
    assert all("reason" in entry for entry in result["omitted"])


# @covers REQ-task-context
@pytest.mark.parametrize("number,budget", [(0, 20), (-1, 20), (1, 0), (1, -1), (True, 20)])
def test_context_rejects_invalid_task_number_or_budget(tmp_path, number, budget):
    item = change.Change(1, "demo", tmp_path / "changes/0001-demo", tmp_path)
    with pytest.raises(ValueError):
        context.build(item, number=number, budget=budget)


# @covers REQ-task-context
def test_context_includes_ratified_invariant_and_separates_candidate(tmp_path):
    repo = tmp_path
    change_root = repo / "changes/0001-demo"
    change_root.mkdir(parents=True)
    (change_root / "tasks.md").write_text(
        "- [ ] Enforce refund cap (INV-refund-cap, REQ-refund-cap) [scope: src/pay.py]\n",
        encoding="utf-8",
    )
    (change_root / "spec").mkdir()
    (change_root / "spec/refunds.md").write_text("""## ADDED Requirements

### Requirement: REQ-refund-cap - Refund is bounded
The system SHALL reject refunds beyond the captured amount.
""", encoding="utf-8")
    (repo / "src").mkdir()
    (repo / "src/pay.py").write_text("def refundable(x): return x\n", encoding="utf-8")
    docs = repo / "docs/system"
    (docs / "candidates").mkdir(parents=True)
    (docs / "domain.md").write_text("""### INV-refund-cap - Refund never exceeds capture

```claim
kind: invariant
status: enforced
truth-source: tests
anchors: [\"src/pay.py#refundable\"]
evidence: [\"test: tests/test_pay.py::test_refund\"]
reviewed: 2026-09-01
```
""", encoding="utf-8")
    (docs / "candidates/domain.md").write_text("""### INV-candidate - Possible rule

```claim
kind: invariant
status: proposed
truth-source: decision
anchors: []
confidence: medium
```
""", encoding="utf-8")
    (repo / "tests").mkdir()
    (repo / "tests/test_pay.py").write_text(
        "# @covers INV-refund-cap\ndef test_refund(): pass\n", encoding="utf-8")
    (repo / "src/other.py").write_text("from pay import refundable\n", encoding="utf-8")
    from tests.conftest import Repo
    git = Repo(repo)
    git._git("init", "-b", "main")
    git._git("config", "user.name", "Test")
    git._git("config", "user.email", "test@example.invalid")
    git._git("add", "-A")
    git._git("commit", "-m", "context fixture")
    item = change.Change(1, "demo", change_root, repo)

    result = context.build(item, 1, 2000)
    kinds = {entry["kind"] for entry in result["items"]}
    assert "invariant" in kinds and "candidate" not in kinds
    assert any(entry["kind"] == "test" and entry["source"] == "tests/test_pay.py"
               for entry in result["items"])
    assert any(entry["kind"] == "requirement" and "SHALL reject refunds" in entry["text"]
               for entry in result["items"])
    deps = derive.build_deps(repo)
    assert "edges" in deps
    assert all(entry.get("candidate") is not True for entry in result["items"])


# @covers REQ-task-context
def test_context_does_not_read_scope_outside_repository(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    outside = tmp_path / "secret.py"
    outside.write_text("secret", encoding="utf-8")
    root = repo / "changes/0001-demo"
    root.mkdir(parents=True)
    (root / "tasks.md").write_text("- [ ] task [scope: ../secret.py]\n", encoding="utf-8")
    item = change.Change(1, "demo", root, repo)

    result = context.build(item, 1, 100)
    assert all(entry["source"] != "../secret.py" for entry in result["items"])


# @covers REQ-task-context
def test_omissions_are_metadata_only_and_scope_finds_invariants(repo):
    repo.write("changes/0001-demo/tasks.md", "- [ ] edit [scope: src/*.py]\n")
    repo.write("src/app.py", "def run(): pass\n")
    repo.write("docs/system/domain.md", """### INV-safety - Always guard
```claim
kind: invariant
status: asserted
anchors: ["src/app.py#run"]
```
Stay safe.
""")
    repo.commit("fixture")
    item = change.Change(1, "demo", repo.root / "changes/0001-demo", repo.root)
    limited = context.build(item, 1, 1)
    assert all("text" not in e for e in limited["omitted"])
    result = context.build(item, 1, 500)
    assert any(e["kind"] == "invariant" and "Stay safe" in e["text"] for e in result["items"])
    assert any(e["kind"] == "symbol" and "run" in e["text"] for e in result["items"])
