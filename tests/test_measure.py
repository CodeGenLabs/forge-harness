"""Real Git and JUnit fixtures for the three full verification measurements."""
import json
import pytest
from forge import gates, measure, verify


# @covers REQ-debt-delta
def test_change_debt_is_relative_and_tracks_uncommitted_comments(repo):
    repo.write(measure.LEDGER, "# Debt\n- [ ] legacy\n")
    repo.write("a.py", "# TODO: legacy\n")
    base = repo.commit("base")
    repo.write(measure.LEDGER, "# Debt\n- [x] legacy\n")
    repo.write("a.py", "s = '# TODO: data'\n# TODO: legacy\n")
    assert measure.debt(repo.root, base)["status"] == "pass"
    repo.write("a.py", "# TODO: legacy\n# FIXME: fix me\n")
    repo.write(measure.LEDGER, "- [ ] new work\n")
    result = measure.debt(repo.root, base)
    assert result["status"] == "fail" and len(result["introduced"]) == 2
    (repo.root/measure.LEDGER).unlink()
    assert measure.debt(repo.root, base)["status"] != "pass"


# @covers REQ-skip-delta
def test_skip_identity_not_count(repo, tmp_path):
    repo.write(measure.BASELINE, json.dumps({"skipped": ["demo::old"]}))
    report = tmp_path / "report.xml"
    for name, status in [("old", "pass"), ("other", "fail")]:
        report.write_text(f'<testsuite><testcase classname="demo" name="{name}"><skipped/></testcase></testsuite>')
        result = measure.skips(repo.root, measure.junit(report))
        assert result["status"] == status
    assert measure.skips(repo.root, None)["status"] == "unavailable"
    report.write_text("<testsuite/>")
    with pytest.raises(ValueError):
        measure.junit(report)


# @covers REQ-skip-delta
def test_only_new_command_result_counts(repo):
    repo.write(measure.BASELINE, '{"skipped":[]}')
    repo.write("runner.py", """import os
from pathlib import Path
Path(os.environ["FORGE_JUNIT_XML"]).write_text('<testsuite><testcase classname="c" name="ok"/></testsuite>')
""")
    one = verify._run(repo.root, "tests", "{python} runner.py", 20)
    assert one["junit"]["total"] == 1
    repo.write("runner.py", "pass")
    two = verify._run(repo.root, "tests", "{python} runner.py", 20)
    assert not two.get("junit")


# @covers REQ-claim-rules
def test_conformance_uses_comments_and_real_calls(repo):
    repo.write("docs/system/domain.md", """### INV-order - Order
```claim
kind: invariant
status: asserted
anchors: ["code.py#run"]
```
""")
    rule = ".forge/rules/order.yaml"
    repo.write(rule, "claim: INV-order\npath: code.py\nsymbol: run\norder: [build, test]\n")
    def check(body):
        repo.write("code.py", "def run():\n    "+body+"\n")
        return next(r for r in gates.run_gate(repo.root, "verify:post", None)
                    if r.gate.check == "drift.rules_conformance")
    good = check("# forge:INV-order\n    build(); test()")
    assert good.available and good.passed
    assert check("# forge:INV-order\n    test(); build()").blocks
    assert check("'forge:INV-order'\n    build(); test()").blocks
    repo.write(rule, "claim: [")
    assert check("pass").blocks


# @covers REQ-skip-delta
def test_deleting_or_expanding_baseline_cannot_hide_regression(repo):
    repo.write(measure.BASELINE, '{"skipped":["a::old"]}')
    base = repo.commit("baseline")
    results = {"total": 2, "skipped": ["a::new"]}
    repo.write(measure.BASELINE, '{"skipped":["a::new"]}')
    assert measure.skips(repo.root, results, base)["status"] == "fail"
    (repo.root / measure.BASELINE).unlink()
    assert measure.skips(repo.root, results, base)["status"] == "unavailable"


# @covers REQ-claim-rules
def test_staged_rule_removal_and_nested_calls_cannot_pass(repo):
    repo.write("docs/system/domain.md", """### INV-order - Order
```claim
kind: invariant
status: asserted
anchors: ["code.py#run"]
```
""")
    path = ".forge/rules/order.yaml"
    repo.write(path, "claim: INV-order\npath: code.py\nsymbol: run\norder: [build, test]\n")
    repo.write("code.py", "def run():\n    # forge:INV-order\n    def nested(): build()\n    test()\n")
    repo.commit("rules")
    assert measure.conformance(repo.root)
    repo.remove(path)
    assert measure.conformance(repo.root)
