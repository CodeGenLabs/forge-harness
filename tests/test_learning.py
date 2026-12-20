from forge import change, learning


# @covers REQ-lesson-proposal
def test_idempotent_proposals_never_edit_store(repo):
    item = change.new_change(repo.root, "lesson")
    repo.write("src/file.py", "x = 1")
    repo.write(f"{item.relative}/tasks.md", "- [x] Work (REQ-one) [scope: src/file.py]\n")
    repo.commit("base")
    args = (item, "Keep values positive", "REQ-one", "src/file.py", "tasks.md")
    assert learning.propose(*args) == learning.propose(*args)
    assert len(list((item.root / "lessons").glob("*.json"))) == 1
    assert not (repo.root / "docs/system").exists()


# @covers REQ-change-search
def test_symbol_and_req_outrank_keyword(repo):
    item = change.new_change(repo.root, "lookup")
    repo.write(f"{item.relative}/tasks.md", "- [x] Work (REQ-one) [scope: src/file.py] src/file.py#run\n")
    repo.write("changes/archive/2025-01-01-0002-other/tasks.md", "Work elsewhere")
    repo.write("changes/archive/2025-01-02-0003-best/tasks.md", "REQ-one src/file.py#run")
    rows = learning.search(item)
    assert len(rows) == 1 and rows[0]["path"].endswith("best")
    assert rows[0]["matches"]["symbols"] == ["src/file.py#run"]


# @covers REQ-lesson-proposal
def test_no_unsupported_or_ratified_claim(repo):
    import pytest
    item = change.new_change(repo.root, "lesson")
    repo.write("docs/system/domain.md", """### INV-pay - Keep values positive
```claim
kind: invariant
status: asserted
anchors: ["src/file.py"]
```
""")
    repo.write("src/file.py", "x = 1")
    repo.write(f"{item.relative}/tasks.md", "- [x] Work (REQ-one) [scope: src/file.py]\n")
    repo.commit("base")
    with pytest.raises(ValueError):
        learning.propose(item, "Other", "REQ-one", "missing.py", "tasks.md")
    with pytest.raises(ValueError):
        learning.propose(item, "Other", "REQ-one", "src/file.py", "")
    assert learning.propose(item, "Keep values positive", "REQ-one", "src/file.py", "tasks.md")["existing"] == "INV-pay"


# @covers REQ-change-search
def test_unreadable_archive_and_retired_claim(repo):
    item = change.new_change(repo.root, "find")
    repo.write(f"{item.relative}/tasks.md", "INV-old")
    repo.write("docs/system/domain.md", """### INV-old - Retired
```claim
kind: invariant
status: retired
```
""")
    assert learning.search(item) == []
    repo.write("changes/archive/2025-01-01-0002-other/tasks.md", "INV-old")
    repo.write("changes/archive/2025-01-01-0003-broken/tasks.md", b"\xff")
    assert learning.search(item)[0]["claims"]["INV-old"] == "retired"


# @covers REQ-change-search
def test_advisory_cli(repo, capsys):
    import json
    from forge.cli import main
    change.new_change(repo.root, "lookup")
    for name in ("similar", "waves"):
        assert main([name, "--change", "1", "--json", "--repo", str(repo.root)]) == 0
        assert isinstance(json.loads(capsys.readouterr().out), dict)
