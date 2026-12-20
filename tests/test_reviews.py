import json

import pytest

from forge import change, reviews


def _item(repo):
    repo.write("src/app.py", "value = 1\n")
    repo.commit("base")
    item = change.new_change(repo.root, "review", track="C")
    repo.write(f"{item.relative}/spec/work/spec.md", """## ADDED Requirements

### Requirement: REQ-review-1 - Review change
Forge SHALL review this change.

#### Scenario: Accepted behavior
- Given an input
- When it is handled
- Then output is returned
""")
    repo.write("src/app.py", "value = 2\n")
    repo.write(f"{item.relative}/evidence/run.txt", "test passed\n")
    return item


# @covers REQ-spec-review
def test_packet_exposes_scenarios_diff_and_evidence(repo):
    item = _item(repo)
    packet = reviews.packet(item)
    assert packet["scenarios"]["REQ-review-1"]
    assert any(row["path"] == "src/app.py" for row in packet["diff"])
    assert packet["evidence"]


# @covers REQ-spec-review
def test_missing_scenario_cannot_be_approved(repo):
    item = _item(repo)
    with pytest.raises(ValueError, match="scenario"):
        reviews.record(item, "spec", "REQ-review-1", "approve", [],
                       reviewer="human", scenarios=[])


# @covers REQ-technical-review
def test_reviews_are_separate_and_stale_after_source_changes(repo):
    item = _item(repo)
    reviews.record(item, "spec", "REQ-review-1", "approve", ["scenario checked"],
                   reviewer="human", scenarios=["Accepted behavior"])
    reviews.record(item, "technical", "REQ-review-1", "changes", ["assertion"],
                   reviewer="human", severity="blocking", location="src/app.py:1",
                   reproduction="run test", correction="check value")
    summary = reviews.summary(item)
    assert summary["spec"]["REQ-review-1"]["valid"]
    assert summary["technical"]["REQ-review-1"]["verdict"] == "changes"
    repo.write("src/app.py", "value = 3\n")
    assert not reviews.summary(item)["spec"]["REQ-review-1"]["valid"]


# @covers REQ-technical-review
def test_technical_findings_are_structured_and_rounds_escalate(repo):
    item = _item(repo)
    with pytest.raises(ValueError, match="severity"):
        reviews.record(item, "technical", "REQ-review-1", "changes", ["finding"],
                       reviewer="human")
    for _ in range(3):
        reviews.record(item, "technical", "REQ-review-1", "changes", ["finding"],
                       reviewer="human", severity="blocking", location="src/app.py:1",
                       reproduction="run check", correction="fix check")
    assert reviews.summary(item)["escalated"]
    with pytest.raises(ValueError, match="round limit"):
        reviews.record(item, "technical", "REQ-review-1", "changes", ["finding"],
                       reviewer="human", severity="blocking", location="src/app.py:1",
                       reproduction="run check", correction="fix check")


# @covers REQ-technical-review
def test_branch_review_requires_empty_requirement(repo):
    item = _item(repo)
    with pytest.raises(ValueError, match="empty requirement"):
        reviews.record(item, "branch", "REQ-review-1", "approve", ["diff reviewed"],
                       reviewer="human")
    entry = reviews.record(item, "branch", "", "approve", ["diff reviewed"],
                           reviewer="human")
    assert entry["kind"] == "branch"



# @covers REQ-spec-review
def test_review_needs_evidence_and_exposes_real_diff(repo):
    item = _item(repo)
    with pytest.raises(ValueError, match="evidence"):
        reviews.record(item, "spec", "REQ-review-1", "approve", [], reviewer="human",
                       scenarios=["Accepted behavior"])
    assert "value = 2" in reviews.packet(item)["patch"]


# @covers REQ-technical-review
def test_branch_round_cap_requires_human_and_resolution_is_explicit(repo):
    item = _item(repo)
    for _ in range(3):
        reviews.record(item, "branch", "", "changes", ["diff"], reviewer="reviewer",
                       correction="resolve scope")
    assert reviews.summary(item)["escalated"]
    assert reviews.summary(item)["branch"]["resolution"] == "open"
