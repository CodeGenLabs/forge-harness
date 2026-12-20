import pytest

from forge import change, policy


# @covers REQ-execution-profile
@pytest.mark.parametrize("profile", [None, "quick", "standard", "critical"])
def test_execution_profile_resolves_rules_with_provenance(repo, profile):
    item = change.new_change(repo.root, "sample", track="B")
    result = policy.evaluate(item, profile)
    assert result["profile"] == (profile or "standard")
    assert result["required_track"] == "B"
    assert result["blockers"] == []
    assert result["rules"]
    assert all("source" in rule and "rule" in rule for rule in result["rules"])


# @covers REQ-execution-profile
def test_invalid_execution_profile_is_rejected(repo):
    item = change.new_change(repo.root, "sample")
    with pytest.raises(ValueError, match="profile"):
        policy.evaluate(item, "turbo")


# @covers REQ-risk-escalation
def test_policy_escalates_for_custom_trigger(repo):
    item = change.new_change(repo.root, "sample", track="B")
    (repo.root / "src").mkdir()
    (repo.root / "src/api.py").write_text("value = 1\n")
    (item.root / "spec").mkdir()
    (item.root / "spec/change.md").write_text("change\n")
    cfg = repo.root / ".forge/config.yaml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text("execution:\n  triggers: ['src/api.py']\n", encoding="utf-8")
    result = policy.evaluate(item)
    assert result["required_track"] == "C"
    assert result["evidence"]
    assert any("track C required" in blocker for blocker in result["blockers"])


# @covers REQ-risk-escalation
def test_real_change_escalates_and_gate_blocks(repo):
    from forge import gates
    repo.write("docs/system/domain.md", """### API-contract - Public
```claim
kind: api
status: asserted
anchors: ["src/api.py#run"]
```
""")
    repo.write("src/api.py", "def run(): pass")
    repo.commit("base")
    item = change.new_change(repo.root, "api", track="B")
    repo.write("notes.md", "migration ARC-change")
    assert not policy.evaluate(item)["blockers"]
    repo.write("src/api.py", "def run(): return 1")
    assert policy.evaluate(item)["required_track"] == "C"
    repo.commit("change public API")
    assert any(r.blocks and r.gate.check == "policy.risk_escalation"
               for r in gates.run_gate(repo.root, "verify:post", item))
    repo.write("migrations/01.sql", "SELECT 1;")
    assert len(policy.evaluate(item)["evidence"]) == 2


# @covers REQ-execution-profile
def test_invalid_repository_profile(repo):
    repo.write(".forge/config.yaml", "execution: {profile: turbo}")
    item = change.new_change(repo.root, "sample")
    with pytest.raises(ValueError, match="profile"):
        policy.evaluate(item)


# @covers REQ-execution-profile
def test_cli_cannot_weaken_explicit_repository_profile(repo):
    repo.write(".forge/config.yaml", "execution: {profile: critical}")
    item = change.new_change(repo.root, "sample")
    assert policy.evaluate(item, "quick")["profile"] == "critical"
