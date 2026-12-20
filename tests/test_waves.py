import pytest
from forge import change, waves


def plan(repo, *tasks):
    item = change.new_change(repo.root, "plan")
    repo.write(f"{item.relative}/tasks.md", "".join(f"- [ ] {t}\n" for t in tasks))
    return waves.plan(item)


# @covers REQ-task-graph
def test_cycle_and_missing(repo):
    with pytest.raises(ValueError, match="1 -> 2 -> 1"):
        plan(repo, "one [depends: 2]", "two [depends: 1]")
    with pytest.raises(ValueError, match="missing"):
        plan(repo, "one [depends: 3]")


# @covers REQ-task-graph
def test_disjoint_contracts_and_dependencies(repo):
    result = plan(repo, "A [scope: a.py] [contract: API-pay]", "B [scope: b.py] [contract: API-pay]",
                  "C [scope: c.py]", "D [depends: 1] [scope: d.py]", "unknown")
    assert result["waves"] == [[1, 3], [2, 4], [5]]
    assert result["conflicts"]


# @covers REQ-task-graph
def test_migrations_and_overlapping_globs_are_serial(repo):
    assert plan(repo, "A [scope: migrations/a.sql]", "B [scope: migrations/b.sql]")["waves"] == [[1], [2]]
    assert plan(repo, "A [scope: src/**]", "B [scope: src/b.py]")["waves"] == [[1], [2]]


# @covers REQ-task-graph
def test_files_on_same_ratified_contract_are_not_parallel(repo):
    repo.write("docs/system/domain.md", """### API-shared - Shared behavior
```claim
kind: api
status: asserted
anchors: ["a.py#run", "b.py#run"]
```
""")
    result = plan(repo, "one [scope: a.py]", "two [scope: b.py]")
    assert result["waves"] == [[1], [2]]
    assert "API-shared" in result["conflicts"][0]["reason"]
