"""Executable, paired RED/GREEN proof for one pytest node."""

import pytest

from forge import tdd
from forge.change import Change


def change(repo):
    root = repo.root / "changes/0001-demo"
    root.mkdir(parents=True)
    (root / "tasks.md").write_text("- [ ] Implement [REQ-demo-1] [scope: tests/test_demo.py]\n", encoding="utf-8")
    return Change(1, "demo", root, repo.root)


# @covers REQ-tdd-proof
def test_red_then_green_pairs_same_node_task_requirement_and_digest(repo):
    item = change(repo)
    test = repo.root / "tests/test_demo.py"
    test.parent.mkdir()
    (repo.root / "src").mkdir()
    (repo.root / "src/demo.py").write_text("def value(): return 0\n", encoding="utf-8")
    test.write_text("from src.demo import value\ndef test_example():\n    assert value() == 1\n", encoding="utf-8")
    red = tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_example", "red")
    assert red["status"] == "assertion"
    (repo.root / "src/demo.py").write_text("def value(): return 1\n", encoding="utf-8")
    green = tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_example", "green")
    assert green["status"] == "pass"
    assert tdd.records(item)[1]["valid"] is True


# @covers REQ-tdd-proof
def test_missing_node_runner_error_and_option_injection_are_distinguished(repo):
    item = change(repo)
    with pytest.raises(ValueError):
        tdd.run(item, 1, "REQ-demo-1", "--version", "red")
    result = tdd.run(item, 1, "REQ-demo-1", "tests/missing.py::test_nope", "green")
    assert result["status"] in {"fail", "unknown"}
    assert tdd.records(item)


# @covers REQ-tdd-proof
def test_editing_test_after_green_invalidates_pair(repo):
    item = change(repo)
    test = repo.root / "tests/test_demo.py"
    test.parent.mkdir()
    (repo.root / "src").mkdir()
    (repo.root / "src/demo.py").write_text("def value(): return 0\n", encoding="utf-8")
    test.write_text("from src.demo import value\ndef test_example():\n    assert value() == 1\n", encoding="utf-8")
    tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_example", "red")
    (repo.root / "src/demo.py").write_text("def value(): return 1\n", encoding="utf-8")
    tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_example", "green")
    test.write_text(test.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8")
    assert tdd.records(item)[0]["valid"] is False
    assert (item.root / "quality/tdd.json").is_file()


# @covers REQ-tdd-proof
def test_skip_setup_error_and_new_nonassertion_red_cannot_prove_green(repo):
    item = change(repo)
    test = repo.root / "tests/test_demo.py"
    test.parent.mkdir()
    test.write_text(
        "import pytest\n"
        "@pytest.fixture\n"
        "def broken(): raise RuntimeError('setup broke')\n"
        "def test_skip(): pytest.skip('not applicable')\n"
        "def test_setup(broken): assert True\n",
        encoding="utf-8",
    )
    skipped = tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_skip", "red")
    assert skipped["status"] == "skipped"
    setup = tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_setup", "red")
    assert setup["status"] == "error"
    green = tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_skip", "green")
    assert green["valid"] is False
    # The newer setup-error red attempt supersedes an older valid assertion red.
    (repo.root / "tests/test_demo.py").write_text("def test_setup(): assert True\n", encoding="utf-8")
    tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_setup", "red")
    (repo.root / "tests/test_demo.py").write_text("def test_setup(): assert True\n", encoding="utf-8")
    green = tdd.run(item, 1, "REQ-demo-1", "tests/test_demo.py::test_setup", "green")
    assert green["valid"] is False


# @covers REQ-tdd-proof
def test_requirement_must_belong_to_task(repo):
    with pytest.raises(ValueError, match="requirement"):
        tdd.run(change(repo), 1, "REQ-other", "tests/a.py::test_x", "red")
