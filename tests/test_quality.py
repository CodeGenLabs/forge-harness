from forge import change, gates, quality


def fixture(repo):
    repo.commit("base")
    item = change.new_change(repo.root, "links", track="B")
    repo.write(f"{item.relative}/tasks.md", "- [x] Work (REQ-one, REQ-two) [scope: tests/test_a.py]\n")
    repo.write(f"{item.relative}/spec/work/spec.md", "## ADDED Requirements\n" + "".join(
        f"\n### Requirement: {req} - Work\nForge SHALL run.\n\n#### Scenario: Demo\n- Given an input\n- When run\n- Then pass\n"
        for req in ("REQ-one", "REQ-two")))
    repo.write("tests/test_a.py", "# @covers REQ-one REQ-two\ndef test_shared(): pass\n"
               "# @covers REQ-one\ndef test_more(): pass\n")
    repo.commit("fixture")
    return item


# @covers REQ-quality-matrix
def test_links_do_not_prove_execution_or_impose_new_default(repo):
    item = fixture(repo)
    report = quality.matrix(item)
    assert not report["blockers"]
    a, b = report["rows"]
    assert len(a["tests"]) == 2 and len(b["tests"]) == 1
    assert a["tasks"] == [1] and not a["verified"]
    assert a["scenarios"][0]["title"] == "Demo"
    item.meta["quality_requirements"] = ["REQ-one"]
    assert quality.matrix(item)["blockers"] == ["REQ-one"]
    assert any(i.code == "quality.incomplete" for i in gates.verification_issues(repo.root, item))


# @covers REQ-quality-matrix
def test_failed_skipped_and_unexecuted_are_distinct(repo, monkeypatch):
    item = fixture(repo)
    records = [dict(req="REQ-one", task=1, node="tests/test_a.py::test_shared", phase="green",
                    valid=False, status="skipped")]
    monkeypatch.setattr(quality.tdd, "records", lambda item: records)
    first = quality.matrix(item)["rows"][0]
    assert {t["status"] for t in first["tests"]} == {"skipped", "not_run"}
    records[0]["status"] = "fail"
    assert not quality.matrix(item)["rows"][0]["verified"]


# @covers REQ-quality-matrix
def test_quality_commands(repo, capsys):
    import json
    from forge.cli import main
    fixture(repo)
    for args, key in [(["health"], "anchors"), (["matrix", "--change", "1"], "rows"),
                      (["review", "packet", "--change", "1"], "scenarios"),
                      (["tdd", "list", "--change", "1"], "records")]:
        assert main([*args, "--json", "--repo", str(repo.root)]) == 0
        assert key in json.loads(capsys.readouterr().out)
