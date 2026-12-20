"""Gates, verification and the archive fold - and the M3 acceptance run.

The end-to-end test at the bottom is the milestone's acceptance criterion:
create a change, write artifacts by hand, watch each gate fail for the right
reason and then pass, verify, archive, and finish with `forge check` clean.
"""

from __future__ import annotations

import json
from datetime import date

import pytest

from forge import change, derive, gates, spec, verify
from forge.cli import main

TODAY = date(2026, 9, 11)

PAY = '''\
# forge:CMP-payments
def refundable(captured, settled):  # forge:INV-refund-cap
    return captured - settled
'''

TESTS = '''\
# @covers INV-refund-cap
def test_bounded():
    assert True
'''

COMPONENT = """\

### CMP-payments - Capture, refund and their money arithmetic

```claim
kind: component
status: asserted
truth-source: decision
anchors: ["src/pay.py"]
reviewed: 2026-09-01
```

Owns every decision about how much money may move and when. It must reject an
overdraw at its boundary rather than clamping.
"""

INVARIANT = """\

### INV-refund-cap - A refund never exceeds the captured amount

```claim
kind: invariant
status: enforced
truth-source: tests
anchors: ["src/pay.py#refundable"]
evidence:
  - test: "tests/test_pay.py::test_bounded"
reviewed: 2026-09-01
```

Partial refunds accumulate: what is bounded is the sum of settled refunds. An
attempt over the balance must be rejected at the boundary.
"""

DELTA = """\
## Purpose

How money is captured from an authorisation and returned to a payer, and what
bounds each of those movements.

## ADDED Requirements

### Requirement: REQ-refunds-1 - An operator can refund a settled payment
The system SHALL allow a refund against any settled payment up to its remaining
refundable balance.

#### Scenario: Partial refund within balance
- **WHEN** an operator refunds 30 against a payment of 100 with no prior refunds
- **THEN** the refund settles and the remaining refundable balance is 70
"""

ACCOUNT = """\
# Impact

## Claims touched

### Unaffected
- CMP-payments - the new function lands inside the existing component boundary

### Updated
- INV-refund-cap - the bound is now enforced by a guard in refund()
"""

TASKS = """\
## Tasks

- [x] Write the failing test for the over-balance case (REQ-refunds-1)
- [x] Add the guard in refund() (REQ-refunds-1)
- [ ] chore: tidy the imports
"""

COMMANDS = """\

commands:
  build: python -c "pass"
  typecheck: python -c "pass"
  lint: python -c "pass"
  test: python -c "pass"
  # Declared `none` for the same reason a pure-Python library declares
  # `build: none`: this fixture has no browser UI, and saying so is a
  # different answer from saying nothing. Adding `ui` to CONDITIONS made
  # every existing project `unproven` until it answers - a real migration
  # cost, taken rather than special-cased away.
  ui: none
"""


def append(repo, path: str, text: str) -> None:
    target = repo.root / path
    target.write_text(target.read_text(encoding="utf-8") + text, encoding="utf-8")


def sync(repo) -> None:
    derive.derive_all(repo.root)
    repo.commit("chore: sync derived tier")


@pytest.fixture
def project(repo):
    repo.write("src/pay.py", PAY)
    repo.write("tests/test_pay.py", TESTS)
    main(["init", "--repo", str(repo.root)])
    append(repo, "docs/system/components.md", COMPONENT)
    append(repo, "docs/system/domain.md", INVARIANT)
    append(repo, ".forge/config.yaml", COMMANDS)
    repo.commit("a project with two claims")
    sync(repo)
    opened = change.new_change(repo.root, "refund support", today=TODAY)
    opened.meta["skip_evidence"] = "non-visual: lifecycle fixture"
    opened.write_meta()
    repo.commit("open a change")
    sync(repo)
    return repo


def item(repo) -> change.Change:
    return change.find_change(repo.root, "1")


def write(repo, name: str, text: str) -> None:
    target = item(repo).root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def run(repo, point: str, reference: str | None = "1") -> list[gates.GateResult]:
    return gates.run_gate(repo.root, point,
                          change.find_change(repo.root, reference) if reference else None)


# ---------------------------------------------------------------------------
# The gate table
# ---------------------------------------------------------------------------

def test_the_default_table_matches_the_architecture_document(repo):
    table = gates.load_gates(repo.root)
    assert [(g.point, g.check) for g in table] == [
        ("investigate:pre", "derived.freshness"),
        ("spec:post", "store.spec_grammar"),
        ("impact:post", "trace.claim_touch_complete"),
        ("analyze:post", "trace.requirement_task_coverage"),
        ("analyze:post", "policy.risk_escalation"),
        ("implement:pre", "derived.freshness"),
        ("implement:task:post", "task.scope_and_covers"),
        ("verify:post", "verify.definition_of_done"),
        ("verify:post", "policy.risk_escalation"),
        ("verify:post", "drift.rules_conformance"),
        ("sync:pre", "store.valid"),
        # The claim-touch check, declared a second time. `impact:post` runs it
        # before the code exists and only reports; this one decides.
        ("sync:pre", "trace.claim_touch_complete"),
        ("converge:post", "repo.clean"),
    ]


def test_the_claim_touch_check_is_advisory_early_and_blocking_late(repo):
    """Blocking on a forecast means blocking on an empty set: at `impact:post`
    the track-C diff holds the change's artifacts and no code."""
    by_point = {(g.point, g.check): g for g in gates.load_gates(repo.root)}
    assert by_point[("impact:post", "trace.claim_touch_complete")].blocking is False
    assert by_point[("sync:pre", "trace.claim_touch_complete")].blocking is True


def test_a_project_can_replace_the_table(project):
    (project.root / ".forge/config.yaml").write_text(
        "gates:\n  - point: spec:post\n    check: store.valid\n    blocking: false\n",
        encoding="utf-8")
    table = gates.load_gates(project.root)
    assert len(table) == 1
    assert table[0].blocking is False


def test_an_unimplemented_check_never_passes_silently(project):
    """A gate that succeeds because nobody wrote its check is worse than no
    gate: it is evidence of a check that did not happen."""
    results = run(project, "implement:task:post")
    assert len(results) == 1
    assert results[0].available is False
    assert "proves nothing" in results[0].issues[0].message
    # It used to assert "M4" was named. M4 shipped without bringing this check,
    # so the message named a debt that had been settled without being paid -
    # and the test was holding that lie in place. The message now says what is
    # missing, which cannot age the same way.
    assert "Waiting on:" in results[0].issues[0].message
    assert "unscheduled" in results[0].issues[0].message


def test_an_unimplemented_check_does_not_block_either(project):
    """It cannot be acted on, so blocking on it would stop every lifecycle at
    this milestone. It is reported as unproven instead."""
    assert not any(r.blocks for r in run(project, "implement:task:post"))


def test_a_non_blocking_gate_still_reports_what_it_found(project):
    """`blocking` decides the exit code, never whether the reader is told."""
    project.write("src/other.py", "x = 1\n")
    project.commit("make the derived tier stale")
    results = run(project, "investigate:pre", reference=None)
    assert results[0].errors
    assert not results[0].blocks


def test_the_same_check_at_a_later_point_does_block(project):
    """Under default `workflow.verify_on_merge_only: true`, `implement:pre` is
    advisory so iterative coding is never blocked by derived-tier lag; setting
    `verify_on_merge_only: false` restores strict blocking before `implement`."""
    project.write("src/other.py", "x = 1\n")
    project.commit("make the derived tier stale")

    advisory = run(project, "implement:pre")[0]
    assert advisory.errors
    assert not advisory.blocks

    cfg = (project.root / ".forge/config.yaml").read_text(encoding="utf-8")
    cfg += "\nworkflow:\n  verify_on_merge_only: false\n"
    (project.root / ".forge/config.yaml").write_text(cfg, encoding="utf-8")
    assert run(project, "implement:pre")[0].blocks


def test_an_unknown_point_is_a_usage_error(project, capsys):
    assert main(["gate", "nope:post", "--change", "1",
                 "--repo", str(project.root)]) == 2
    assert "no gate is declared" in capsys.readouterr().err


def test_a_change_scoped_check_without_a_change_says_so(project):
    results = run(project, "impact:post", reference=None)
    assert results[0].errors[0].code == "gate.needs_change"


# ---------------------------------------------------------------------------
# The gates in sequence
# ---------------------------------------------------------------------------

def test_spec_post_blocks_until_a_delta_exists(project):
    assert run(project, "spec:post")[0].blocks
    write(project, "spec/payments/spec.md", DELTA)
    assert not run(project, "spec:post")[0].blocks


def test_spec_post_accepts_a_named_skip(project):
    changed = item(project)
    changed.meta["skip_spec"] = "log format only, no observable behaviour changes"
    changed.write_meta()
    assert not run(project, "spec:post")[0].blocks


def touch_gate(repo, point: str):
    return next(r for r in run(repo, point)
                if r.gate.check == "trace.claim_touch_complete")


def test_sync_pre_blocks_until_every_claim_is_accounted_for(project):
    """Moved here from `impact:post`, which on track C runs before any code
    exists and so checks an account against an empty diff."""
    project.write("src/pay.py", PAY.replace("return captured - settled",
                                            "return max(0, captured - settled)"))
    assert touch_gate(project, "sync:pre").blocks
    write(project, "impact.md", ACCOUNT)
    assert not touch_gate(project, "sync:pre").blocks


def test_impact_post_reports_the_same_finding_without_blocking(project):
    """`blocking` decides the exit code, never whether the reader is told."""
    project.write("src/pay.py", PAY.replace("return captured - settled",
                                            "return max(0, captured - settled)"))
    result = touch_gate(project, "impact:post")
    assert result.blocks is False
    assert result.errors


def test_analyze_post_blocks_until_tasks_discharge_the_requirements(project):
    write(project, "spec/payments/spec.md", DELTA)
    result = run(project, "analyze:post")[0]
    assert result.blocks
    assert "REQ-refunds-1" in result.errors[0].message
    write(project, "tasks.md", TASKS)
    assert not run(project, "analyze:post")[0].blocks


def test_a_task_naming_no_requirement_blocks(project):
    """Work nobody agreed to is how a change grows past what was approved."""
    write(project, "spec/payments/spec.md", DELTA)
    write(project, "tasks.md", TASKS + "- [ ] Also rewrite the scheduler\n")
    result = run(project, "analyze:post")[0]
    assert result.blocks
    assert "names no requirement" in result.errors[-1].message


def test_a_chore_task_needs_no_requirement(project):
    write(project, "spec/payments/spec.md", DELTA)
    write(project, "tasks.md", TASKS)
    assert not run(project, "analyze:post")[0].blocks


def test_converge_post_blocks_on_a_dirty_tree(project):
    """An archive taken over a dirty tree records a state that never existed."""
    project.write("src/scratch.py", "x = 1\n")
    assert run(project, "converge:post")[0].blocks


def test_converge_post_passes_on_a_clean_tree(project):
    assert not run(project, "converge:post")[0].blocks


# ---------------------------------------------------------------------------
# verify
# ---------------------------------------------------------------------------

def test_verify_records_every_condition_not_just_the_tests(project):
    write(project, "spec/payments/spec.md", DELTA)
    report = verify.verify(project.root, item(project))
    assert set(report["gates"]) == set(verify.CONDITIONS)


def test_an_undeclared_command_is_unavailable_and_blocks_the_verdict(project):
    """Guessing `npm test` because a package.json exists is how a report goes
    green for a suite that never ran."""
    (project.root / ".forge/config.yaml").write_text("version: 1\n", encoding="utf-8")
    report = verify.verify(project.root, item(project))
    assert report["gates"]["tests"]["status"] == "unavailable"
    assert report["verdict"] == "unproven"


def test_ui_is_a_condition_of_its_own(project):
    """Type-checking, linting and the build all pass while the layout breaks,
    so a broken layout needs a check that is not one of those three.

    The kernel renders nothing: `ui` runs the line the project declared, which
    is expected to be that project's own Playwright and axe suite. Undeclared
    behaves like every other command - `unavailable`, never a guess.
    """
    # The fixture answers `ui: none`. "This project has no such step" and
    # "nobody has said" are different answers, and only the second is a debt -
    # a project with no browser must not be permanently unproven for lacking
    # one.
    report = verify.verify(project.root, item(project))
    assert "ui" in report["gates"]
    assert report["gates"]["ui"]["status"] == "skipped"

    # Undeclared is `unavailable`, exactly like every other command. Guessing
    # a browser suite because a package.json exists is the same failure as
    # guessing `npm test`.
    config = project.root / ".forge/config.yaml"
    config.write_text(config.read_text(encoding="utf-8").replace("  ui: none\n", ""),
                      encoding="utf-8")
    report = verify.verify(project.root, item(project))
    assert report["gates"]["ui"]["status"] == "unavailable"
    assert report["verdict"] == "unproven"


def test_a_kernel_owed_condition_is_pending_and_does_not_block(project):
    """The line is who owes the work. A project waiting on a ledger the
    harness has not shipped cannot act on the finding at all, and a verdict
    nobody can reach is one people route around."""
    report = verify.verify(project.root, item(project))
    # `drift` left this list when the ledger shipped, which is what the list is
    # for: it names what the kernel still owes, and shrinks as the kernel pays.
    assert report["pending"] == ["debt", "no_new_skips"]
    assert report["gates"]["debt"]["status"] == "pending"
    assert report["verdict"] == "pass"


def test_a_clean_ledger_passes_the_drift_condition(project):
    """No entries, nothing open, so nothing is owed - and the condition says
    `pass` rather than staying silent about a store it did check."""
    report = verify.verify(project.root, item(project))
    assert report["gates"]["drift"]["status"] == "pass"
    assert report["gates"]["drift"]["open"] == []


def test_an_undischarged_requirement_fails_verification(project):
    write(project, "spec/payments/spec.md", DELTA)
    report = verify.verify(project.root, item(project))
    assert report["gates"]["requirement_cover"]["undischarged"] == ["REQ-refunds-1"]
    assert report["verdict"] == "fail"


def test_a_tagged_test_discharges_it(project):
    write(project, "spec/payments/spec.md", DELTA)
    project.write("tests/test_pay.py",
                  TESTS + "\n\n# @covers REQ-refunds-1\ndef test_over():\n    assert True\n")
    project.commit("tag the test")
    sync(project)
    report = verify.verify(project.root, item(project))
    assert report["gates"]["requirement_cover"]["status"] == "pass"


def test_a_failing_command_fails_the_verdict_and_keeps_its_output(project):
    (project.root / ".forge/config.yaml").write_text(
        "version: 1\n\ncommands:\n  build: python -c \"import sys; "
        "sys.stderr.write('boom\\n'); sys.exit(3)\"\n",
        encoding="utf-8")
    report = verify.verify(project.root, item(project))
    assert report["gates"]["build"]["status"] == "fail"
    assert report["gates"]["build"]["exit"] == 3
    assert "boom" in report["gates"]["build"]["tail"]


def test_an_unaccounted_claim_fails_verification(project):
    # Edits `refundable`, which `INV-refund-cap` anchors - appending an
    # unrelated function beside it would leave the invariant merely nearby, and
    # nearby owes no account. This fixture writes no impact.md, so the claim is
    # touched and unaccounted, which is the thing under test.
    edited = PAY.replace("return captured - settled",
                         "return max(0, captured - settled)")
    assert edited != PAY, "the fixture body moved; this test edits nothing"
    project.write("src/pay.py", edited)
    report = verify.verify(project.root, item(project))
    assert report["gates"]["claim_touch"]["status"] == "fail"
    assert "INV-refund-cap" in report["gates"]["claim_touch"]["unaccounted"]


def test_no_run_records_the_commands_as_unproven(project):
    report = verify.verify(project.root, item(project), run_commands=False)
    assert report["gates"]["tests"]["status"] == "unavailable"
    assert "--no-run" in report["gates"]["tests"]["reason"]


def test_a_waiver_is_recorded_in_the_report(project):
    report = verify.verify(project.root, item(project), waived=("drift",))
    assert report["gates"]["drift"]["status"] == "waived"
    assert report["waived"] == ["drift"]


def test_verify_writes_the_report(project, capsys):
    assert main(["verify", "--change", "1", "--repo", str(project.root)]) == 0
    target = item(project).root / verify.VERIFICATION_FILE
    assert json.loads(target.read_text(encoding="utf-8"))["verdict"] == "pass"
    out = capsys.readouterr().out
    assert "still unchecked by this kernel" in out


def test_verify_post_reads_the_report(project):
    result = next(r for r in run(project, "verify:post")
                  if r.gate.check == "verify.definition_of_done")
    assert result.blocks
    main(["verify", "--change", "1", "--repo", str(project.root)])
    result = next(r for r in run(project, "verify:post")
                  if r.gate.check == "verify.definition_of_done")
    assert not result.blocks


# ---------------------------------------------------------------------------
# archive
# ---------------------------------------------------------------------------

def test_archive_refuses_without_a_passing_verification(project, capsys):
    write(project, "spec/payments/spec.md", DELTA)
    write(project, "tasks.md", TASKS)
    assert main(["archive", "--change", "1", "--repo", str(project.root)]) == 1
    assert "nothing archived" in capsys.readouterr().err
    assert item(project).root.is_dir()


def test_archive_folds_then_moves(project, capsys):
    _complete(project)
    assert main(["archive", "--change", "1", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 0
    folded = project.root / spec.SPECS_DIR / "payments/spec.md"
    assert "REQ-refunds-1" in folded.read_text(encoding="utf-8")
    archived = project.root / change.ARCHIVE_DIR / "2026-09-11-0001-refund-support"
    assert archived.is_dir()
    assert not (project.root / "changes/0001-refund-support").exists()


def test_archive_dry_run_changes_nothing(project, capsys):
    _complete(project)
    assert main(["archive", "--change", "1", "--dry-run",
                 "--repo", str(project.root)]) == 0
    assert "would move" in capsys.readouterr().out
    assert not (project.root / spec.SPECS_DIR / "payments/spec.md").exists()
    assert item(project).root.is_dir()


def test_force_records_which_blockers_were_overridden(project):
    write(project, "spec/payments/spec.md", DELTA)
    write(project, "tasks.md", TASKS)
    assert main(["archive", "--change", "1", "--force", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 0
    archived = project.root / change.ARCHIVE_DIR / "2026-09-11-0001-refund-support"
    meta = (archived / ".forge.yaml").read_text(encoding="utf-8")
    assert "archived_with_blockers" in meta


def test_an_archived_number_is_never_reused(project):
    _complete(project)
    main(["archive", "--change", "1", "--date", "2026-09-11",
          "--repo", str(project.root)])
    assert change.new_change(project.root, "next thing", today=TODAY).number == 2


def test_archive_folds_inline_code_tokens_and_passes_check(project, capsys):
    delta = DELTA.replace(
        "refundable balance.",
        "refundable balance using `{prefix}_API_KEY` at `/api/v1/bots/{id}/pause`.",
    )
    write(project, "spec/payments/spec.md", delta)
    write(project, "impact.md", ACCOUNT)
    write(project, "tasks.md", TASKS)
    project.write("tests/test_pay.py",
                  TESTS + "\n\n# @covers REQ-refunds-1\ndef test_over():\n    assert True\n")
    project.commit("implement and tag")
    sync(project)
    assert not run(project, "spec:post")[0].blocks
    assert main(["verify", "--change", "1", "--repo", str(project.root)]) == 0
    assert main(["archive", "--change", "1", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 0
    project.commit("archive inline token change")
    sync(project)
    capsys.readouterr()
    assert main(["check", "--repo", str(project.root)]) == 0, capsys.readouterr().out


def test_archive_refuses_bare_placeholder_even_with_force(project, capsys):
    write(project, "spec/payments/spec.md",
          DELTA.replace("refundable balance.", "refundable {prefix}_API_KEY balance."))
    write(project, "tasks.md", TASKS)
    gate_results = run(project, "spec:post")
    assert gate_results[0].blocks
    assert any(i.code == "store.placeholder" for i in gate_results[0].errors)

    capsys.readouterr()
    assert main(["archive", "--change", "1", "--force", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 1
    err = capsys.readouterr().err
    assert "store.placeholder" in err
    assert not (project.root / spec.SPECS_DIR / "payments/spec.md").exists()
    assert item(project).root.is_dir()


def test_the_archive_is_not_a_citation(project):
    """It is never an input to any phase, so counting it would keep a retired
    claim looking consulted forever."""
    _complete(project)
    main(["archive", "--change", "1", "--date", "2026-09-11",
          "--repo", str(project.root)])
    project.commit("archive the change")
    sync(project)
    index = (derive.read_json(project.root / derive.DERIVED_DIR / "trace.json")
             or {})["data"]["ids"]
    assert "archive" not in json.dumps(index.get("CMP-payments", {}).get("changes", []))


# ---------------------------------------------------------------------------
# The M3 acceptance run
# ---------------------------------------------------------------------------

def _complete(project) -> None:
    """Take the change all the way to a passing verification."""
    write(project, "spec/payments/spec.md", DELTA)
    write(project, "impact.md", ACCOUNT)
    write(project, "tasks.md", TASKS)
    project.write("tests/test_pay.py",
                  TESTS + "\n\n# @covers REQ-refunds-1\ndef test_over():\n    assert True\n")
    project.commit("implement and tag")
    sync(project)
    main(["verify", "--change", "1", "--repo", str(project.root)])


def test_the_acceptance_case(project, capsys):
    """M3's acceptance: each gate fails for the right reason, then passes;
    verify; archive; the spec delta folds; `forge check` is clean."""
    # Each gate blocks for its own reason before its artifact exists.
    assert run(project, "spec:post")[0].blocks
    write(project, "spec/payments/spec.md", DELTA)
    assert not run(project, "spec:post")[0].blocks

    project.write("src/pay.py", PAY + "\n\ndef refund(c, s, n):\n"
                                      "    if n > c - s:\n        raise ValueError\n"
                                      "    return n\n")
    # Reported at `impact:post`, decided at `sync:pre`: the account is a
    # forecast until the code exists.
    assert touch_gate(project, "impact:post").errors
    assert touch_gate(project, "sync:pre").blocks
    write(project, "impact.md", ACCOUNT)
    assert not touch_gate(project, "sync:pre").blocks

    assert run(project, "analyze:post")[0].blocks
    write(project, "tasks.md", TASKS)
    assert not run(project, "analyze:post")[0].blocks

    project.write("tests/test_pay.py",
                  TESTS + "\n\n# @covers REQ-refunds-1\ndef test_over():\n    assert True\n")
    project.commit("implement and tag")
    sync(project)

    capsys.readouterr()
    assert main(["verify", "--change", "1", "--repo", str(project.root)]) == 0
    assert not run(project, "sync:pre")[0].blocks

    assert main(["archive", "--change", "1", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 0
    project.commit("archive the change")
    sync(project)

    capsys.readouterr()
    assert main(["check", "--repo", str(project.root)]) == 0, capsys.readouterr().out
    assert not run(project, "converge:post", reference=None)[0].blocks

    # The promise now lives in the permanent tier, and the index knows it.
    assert main(["trace", "REQ-refunds-1", "--repo", str(project.root)]) == 0
    out = capsys.readouterr().out
    assert "docs/system/specs/payments/spec.md" in out
    assert "tests/test_pay.py::test_over" in out


def test_a_folded_requirement_is_not_a_dangling_reference(project):
    """The first thing anyone sees after their first archive, if the index
    does not treat a permanent spec as a definition."""
    _complete(project)
    main(["archive", "--change", "1", "--date", "2026-09-11",
          "--repo", str(project.root)])
    project.commit("archive")
    sync(project)
    summary = (derive.read_json(project.root / derive.DERIVED_DIR / "trace.json")
               or {})["data"]["summary"]
    assert summary["dangling_references"] == []


def test_verify_with_amend_auto_syncs_and_amends(project, capsys):
    write(project, "spec/payments/spec.md", DELTA)
    write(project, "impact.md", ACCOUNT)
    write(project, "tasks.md", TASKS)
    project.write("tests/test_pay.py",
                  TESTS + "\n\n# @covers REQ-refunds-1\ndef test_over():\n    assert True\n")
    old_head = project.commit("implement and tag")
    # Derived tier is dirty because sync() was not run.
    capsys.readouterr()
    assert main(["verify", "--change", "1", "--amend", "--repo", str(project.root)]) == 0
    out = capsys.readouterr().out
    assert "auto-synced derived tier" in out
    assert "amended  derived tier" in out
    assert project.head != old_head
    dirty = project._git("status", "--porcelain").strip()
    assert dirty == ""


def test_archive_auto_syncs_and_restamps(project, capsys):
    _complete(project)
    capsys.readouterr()
    assert main(["archive", "--change", "1", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 0
    out = capsys.readouterr().out
    assert "restamped   anchors at HEAD for INV-refund-cap" in out
    assert "auto-synced derived tier" in out
    folded = project.root / spec.SPECS_DIR / "payments/spec.md"
    assert folded.is_file()


def test_archive_with_amend(project, capsys):
    _complete(project)
    old_head = project.head
    capsys.readouterr()
    assert main(["archive", "--change", "1", "--amend", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 0
    out = capsys.readouterr().out
    assert "amended     archive and system docs into HEAD" in out
    assert project.head != old_head
    dirty = project._git("status", "--porcelain").strip()
    assert dirty == ""


# @covers REQ-verify-parallel-commands
def test_verify_runs_commands_and_records_duration_ms(project):
    _complete(project)
    item = change.find_change(project.root, "1")
    report = verify.verify(project.root, item, run_commands=True)
    for gate_name in ("build", "typecheck", "lint", "tests"):
        gate = report["gates"][gate_name]
        assert gate["status"] == "pass"
        assert isinstance(gate.get("duration_ms"), int)
        assert gate["duration_ms"] >= 0


# @covers REQ-verify-parallel-commands
def test_verify_finishes_build_before_starting_tests(project):
    _complete(project)
    # `build` writes a marker file; `test` asserts the marker already exists.
    cfg = (project.root / ".forge/config.yaml").read_text(encoding="utf-8")
    cfg = cfg.replace(
        'build: python -c "pass"',
        'build: python -c "import pathlib, time; time.sleep(0.05); pathlib.Path(\'built.ok\').write_text(\'1\')"',
    ).replace(
        'test: python -c "pass"',
        'test: python -c "import pathlib, sys; sys.exit(0 if pathlib.Path(\'built.ok\').is_file() else 1)"',
    )
    (project.root / ".forge/config.yaml").write_text(cfg, encoding="utf-8")
    item = change.find_change(project.root, "1")
    report = verify.verify(project.root, item, run_commands=True)
    assert report["gates"]["build"]["status"] == "pass"
    assert report["gates"]["tests"]["status"] == "pass"


def test_verify_fast_uses_test_fast_and_skips_ui_and_derived(project, capsys):
    _complete(project)
    cfg = (project.root / ".forge/config.yaml").read_text(encoding="utf-8")
    cfg = cfg.replace(
        'test: python -c "pass"',
        'test: python -c "import sys; sys.exit(1)"\n  test_fast: python -c "import pathlib; pathlib.Path(\'fast.ok\').write_text(\'1\')"',
    ).replace(
        "ui: none",
        'ui: python -c "import sys; sys.exit(1)"',
    )
    (project.root / ".forge/config.yaml").write_text(cfg, encoding="utf-8")

    # Make derived tier stale — `--fast` skips derived_fresh so fast dev verify stays green.
    project.write("src/extra.py", "x = 1\n")
    project.commit("make derived stale")

    assert main(["verify", "--change", "1", "--fast", "--repo", str(project.root)]) == 0
    assert (project.root / "fast.ok").is_file()
    report = verify.read_verification(project.root, item(project))
    assert report["mode"] == "fast"
    assert report["gates"]["ui"]["status"] == "skipped"
    assert report["gates"]["derived_fresh"]["status"] == "skipped"

    # Both verify:post and archive reject `--fast` reports; full verify is required at Merge Gate.
    assert run(project, "verify:post")[0].blocks
    capsys.readouterr()
    assert main(["archive", "--change", "1", "--repo", str(project.root)]) == 1
    assert "--fast" in capsys.readouterr().out


# @covers REQ-verify-functional-evidence
def test_functional_evidence_condition_gates_full_verify_and_skips_in_fast(project):
    _complete(project)
    ch = item(project)
    # Remove fixture skip_evidence so neither walkthrough nor skip_evidence exists.
    ch.meta.pop("skip_evidence", None)
    ch.write_meta()

    # Full verify fails on missing functional_evidence.
    report_missing = verify.verify(project.root, ch)
    assert report_missing["gates"]["functional_evidence"]["status"] == "fail"
    assert report_missing["verdict"] == "fail"

    # --fast defers functional_evidence.
    report_fast = verify.verify(project.root, ch, fast=True)
    assert report_fast["gates"]["functional_evidence"]["status"] == "skipped"

    # Valid walkthrough passes functional_evidence.
    ev_path = ch.root / "evidence/walkthrough.md"
    ev_path.parent.mkdir(parents=True, exist_ok=True)
    ev_path.write_text(
        "# Functional Evidence\n\n### CASE-01\n\n```text\n$ echo ok\nok\n```\n- **Result:** PASS\n",
        encoding="utf-8",
    )
    report_captured = verify.verify(project.root, ch)
    assert report_captured["gates"]["functional_evidence"]["status"] == "pass"
    assert report_captured["verdict"] == "pass"

    # Reasoned skip_evidence also passes functional_evidence.
    ev_path.unlink()
    ch.meta["skip_evidence"] = "non-visual: internal library change"
    ch.write_meta()
    report_skipped = verify.verify(project.root, ch)
    assert report_skipped["gates"]["functional_evidence"]["status"] == "pass"
    assert report_skipped["verdict"] == "pass"





def _freshness_gate(project):
    return next(r for r in run(project, "verify:post")
                if r.gate.check == "verify.definition_of_done")


def _preview(project):
    return main(["archive", "--change", "1", "--dry-run", "--repo", str(project.root)])


# @covers REQ-verify-input-freshness
def test_freshness_committed_source(project, capsys):
    _complete(project)
    project.commit("record report")
    assert _preview(project) == 0
    project.write("src/pay.py", PAY + "\ndef added(): return 3\n")
    project.commit("source changed after verification")
    capsys.readouterr()
    result = _freshness_gate(project)
    assert result.blocks and "stale" in result.errors[0].message
    assert _preview(project) == 1
    output = capsys.readouterr().out
    assert "stale" in output and "forge verify --change 1" in output
    assert item(project).root.is_dir()
    assert not (project.root / spec.SPECS_DIR / "payments/spec.md").exists()


# @covers REQ-verify-input-freshness
def test_freshness_workspace(project):
    _complete(project)
    assert not _freshness_gate(project).blocks
    for path in ("tests/test_pay.py", ".forge/config.yaml", ".forge/schema/feature.yaml",
                 "src/pay.py", "new.py", "docs/system/derived/tests.json",
                 "changes/0001-refund-support/spec/payments/spec.md",
                 "changes/0001-refund-support/evidence/result.txt"):
        target = project.root / path
        old = target.read_bytes() if target.exists() else None
        project.write(path, (old or b"") + b"\n# changed\n")
        assert _freshness_gate(project).blocks, path
        if old is None:
            target.unlink()
        else:
            target.write_bytes(old)
    assert not _freshness_gate(project).blocks
    project.write("src/pay.py", PAY + "\n# staged")
    project._git("add", "src/pay.py")
    project.write("src/pay.py", PAY)
    assert _freshness_gate(project).blocks


# @covers REQ-verify-input-freshness
def test_freshness_publication(project):
    _complete(project)
    assert _preview(project) == 0
    project.commit("report only")
    assert _preview(project) == 0
    project.write("src/another.py", "value = 1\n")
    project.commit("a new input")
    assert main(["verify", "--change", "1", "--amend", "--repo", str(project.root)]) == 0
    assert not _freshness_gate(project).blocks
    assert _preview(project) == 0


# @covers REQ-verify-input-freshness
def test_freshness_invalid_reports(project):
    _complete(project)
    path = item(project).root / verify.VERIFICATION_FILE
    good = json.loads(path.read_text(encoding="utf-8"))
    for key in ("waived", "pending", "base", "skipped", "failing", "unproven"):
        path.write_text(json.dumps({k: v for k, v in good.items() if k != key}), encoding="utf-8")
        assert _freshness_gate(project).blocks, key
    for raw in [b"{", b"[]", bytes([255]), b'{"verdict":"pass"}', *[
            json.dumps({**good, key: val}).encode() for key, val in (
                ("change", "other"), ("mode", "fast"), ("mode", None),
                ("format_version", 99), ("inputs", {}), ("gates", {}), ("commit", None))]]:
        path.write_bytes(raw)
        assert _freshness_gate(project).blocks, raw[:80]
        assert _preview(project) == 1


# @covers REQ-verify-input-freshness
def test_freshness_during_verification(project):
    cfg = project.root / ".forge/config.yaml"
    cfg.write_text(cfg.read_text(encoding="utf-8").replace(
        'test: python -c "pass"', '''test: python -c "from pathlib import Path; Path('new.py').touch()"'''),
        encoding="utf-8")
    report = verify.verify(project.root, item(project))
    assert (project.root / "new.py").exists()
    assert report["verdict"] != "pass"
    assert "input_freshness" in report["failing"]


# @covers REQ-verify-input-freshness
def test_freshness_force_records_stale(project):
    _complete(project)
    project.write("new.py", "pass")
    assert main(["archive", "--change", "1", "--force", "--date", "2026-09-11",
                 "--repo", str(project.root)]) == 0
    archived = project.root / change.ARCHIVE_DIR / "2026-09-11-0001-refund-support"
    assert "verify.definition_of_done" in (archived / change.META_FILE).read_text(encoding="utf-8")


# @covers REQ-verify-input-freshness
def test_freshness_ignored_local_config(project):
    cfg = ".forge/config.yaml"
    project._git("rm", "--cached", cfg)
    project.write(".gitignore", cfg + "\n")
    project.commit("keep local command config out of Git")
    _complete(project)
    assert not _freshness_gate(project).blocks
    append(project, cfg, "\n# edited local commands\n")
    assert _freshness_gate(project).blocks


def _set_pending_policy(project, value):
    append(project, ".forge/config.yaml", f"\nverification:\n  required_pending: {value}\n")
    project.commit("set pending policy")
    sync(project)


def _policy_cli(project, capsys, *flags, expected=0):
    capsys.readouterr()
    assert main(["verify", "--change", "1", "--repo", str(project.root),
                 "--json", *flags]) == expected
    report = json.loads(capsys.readouterr().out)
    assert report == verify.read_verification(project.root, item(project))
    return report


# @covers REQ-verify-pending-policy
def test_pending_policy_advisory_and_legacy(project, capsys):
    _complete(project)
    assert "still unchecked by this kernel" in capsys.readouterr().out
    report = verify.read_verification(project.root, item(project))
    assert report["advisory_pending"] == ["debt", "no_new_skips"]
    assert report["blocking_pending"] == []
    assert _preview(project) == 0
    for key in ("blocking_pending", "advisory_pending", "policy_error"):
        report.pop(key, None)
    verify.write_verification(project.root, item(project), report)
    assert not _freshness_gate(project).blocks
    assert _preview(project) == 0


# @covers REQ-verify-pending-policy
def test_pending_policy_required(project, capsys):
    _set_pending_policy(project, "[no_new_skips]")
    _complete(project)
    out = capsys.readouterr().out
    assert "required but unchecked: no_new_skips" in out
    report = _policy_cli(project, capsys, expected=1)
    assert report["verdict"] == "unproven"
    assert report["blocking_pending"] == ["no_new_skips"]
    assert report["advisory_pending"] == ["debt"]
    assert report["gates"]["no_new_skips"]["status"] == "pending"
    assert _freshness_gate(project).blocks
    assert _preview(project) == 1
    assert "required but unchecked: no_new_skips" in capsys.readouterr().out
    report.update(verdict="pass", blocking_pending=[], advisory_pending=report["pending"])
    verify.write_verification(project.root, item(project), report)
    assert _freshness_gate(project).blocks
    assert _preview(project) == 1


# @covers REQ-verify-pending-policy
def test_pending_policy_conflicting_waiver(project, capsys):
    _set_pending_policy(project, "[debt]")
    report = _policy_cli(project, capsys, "--waive", "debt", expected=1)
    assert report["gates"]["debt"]["status"] == "pending"
    assert report["waived"] == []
    assert "debt" in report["policy_error"]
    assert report["blocking_pending"] == ["debt"]


# @covers REQ-verify-pending-policy
def test_pending_policy_optional_waiver(project, capsys):
    report = _policy_cli(project, capsys, "--waive", "debt")
    assert report["advisory_pending"] == ["no_new_skips"]
    assert report["waived"] == ["debt"]
    assert "ui" in report["skipped"]
    assert not _freshness_gate(project).blocks
    report["advisory_pending"] = []
    verify.write_verification(project.root, item(project), report)
    assert _freshness_gate(project).blocks


# @covers REQ-verify-pending-policy
def test_pending_policy_invalid(project, capsys):
    _set_pending_policy(project, "[typo]")
    report = _policy_cli(project, capsys, expected=1)
    assert report["verdict"] == "unproven"
    assert "verification.required_pending" in report["policy_error"]
    assert _freshness_gate(project).blocks


# @covers REQ-verify-pending-policy
def test_pending_policy_fail_precedence(project, capsys):
    _set_pending_policy(project, "[debt]")
    cfg = project.root / ".forge/config.yaml"
    cfg.write_text(cfg.read_text(encoding="utf-8").replace(
        'test: python -c "pass"', 'test: python -c "raise SystemExit(1)"'), encoding="utf-8")
    report = _policy_cli(project, capsys, expected=1)
    assert report["verdict"] == "fail" and "tests" in report["failing"]
    assert report["blocking_pending"] == ["debt"]


# @covers REQ-verify-pending-policy
def test_pending_policy_fast_and_stale(project, capsys):
    _complete(project)
    append(project, ".forge/config.yaml", "\nverification:\n  required_pending: [debt]\n")
    assert _preview(project) == 1
    assert "stale" in capsys.readouterr().out
    report = _policy_cli(project, capsys, "--fast", expected=1)
    assert report["blocking_pending"] == ["debt"]
    assert _preview(project) == 1
    assert "--fast" in capsys.readouterr().out


# @covers REQ-verify-pending-policy
def test_pending_policy_rejects_claim_of_unmeasured_pass(project):
    _set_pending_policy(project, "[debt]")
    _complete(project)
    report = verify.read_verification(project.root, item(project))
    report["gates"]["debt"] = {"status": "pass"}
    report.update(verdict="pass", pending=["no_new_skips"], blocking_pending=[])
    verify.write_verification(project.root, item(project), report)
    assert _freshness_gate(project).blocks
    assert _preview(project) == 1
