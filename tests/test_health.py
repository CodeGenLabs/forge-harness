"""Knowledge health uses the same committed fingerprints as drift."""
from forge import health, ledger


# @covers REQ-store-health
def test_mixed_anchor_counts_and_ledger_history(repo):
    for name in ("stable", "edit", "gone", "signature"):
        repo.write(name + ".py", f"# {name}\ndef run(x):\n    return x\n")
    repo.write("gone.py", "def run(z):\n    return z * 99999\n")
    sha = repo.commit("source")
    refs = [f"{name}.py#run@{sha}" for name in ("stable", "edit", "gone", "signature")]
    repo.write("docs/system/domain.md", f"""### INV-mixed - Multiple sources
```claim
kind: invariant
status: asserted
anchors: {refs}
```
""")
    repo.write("docs/system/candidates/domain.md", f"""### INV-proposal - Candidate
```claim
kind: invariant
status: proposed
anchors: ['gone.py#run@{sha}']
```
""")
    repo.write("edit.py", "def run(x):\n    return x+1\n")
    repo.write("signature.py", "def run(x, y):\n    return x+y\n")
    repo.remove("gone.py")
    ledger.write_ledger(repo.root, [ledger.Entry("D-001", title="Mixed drift", claim="INV-mixed", status="resolved",
                                                verdict="confirmed", detected="2026-01-02")])
    repo.commit("change")
    result = health.report(repo.root)
    assert result["claims"] == 2 and result["anchors"] == 5
    assert result["anchor_counts"] == {"fresh": 1, "missing": 2, "shifted": 1, "stale": 1}
    assert result["priority"] == ["INV-mixed"]
    assert result["rows"][0]["ledger"][0]["status"] == "resolved"
    assert not result["rows"][0]["open_entries"]
    assert result["rows"][1]["candidate"]
    assert repo._git("status", "--porcelain") == ""
