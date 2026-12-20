# Tasks
## File Structure
Budget: seven existing feature deltas and one CLI compatibility regression.
- [x] Cover packaged command success, missing skill and local paths, then correct the shared pointer and run targeted tests (REQ-host-skill-command) [scope: tests/test_hosts.py, src/forge/hosts.py, src/forge/cli.py]
- [x] Test failed and competing opens, implement guarded creation and verify existing success paths (REQ-change-atomic-open) [scope: tests/test_change.py, src/forge/change.py, src/forge/cli.py]
- [x] Reproduce stale acceptance, bind full reports to inputs, share validation and exercise all scenarios (REQ-verify-input-freshness) [scope: src/forge/verify.py, src/forge/gates.py, src/forge/cli.py, tests/test_lifecycle.py]
- [x] Exercise active-task isolation, persist the validated selection, enforce safe paths and document usage (REQ-guard-task-scope) [scope: src/forge/guard.py, src/forge/cli.py, tests/test_guard.py, src/forge/_skills/implement/SKILL.md, .agent/skills/implement/SKILL.md, docs/en/cli-reference.md, docs/vi/cli-reference.md, docs/ja/cli-reference.md]
- [x] Reproduce missing policy handling, configure and enforce pending decisions, verify CLI and both consumers, document rules (REQ-verify-pending-policy) [scope: src/forge/config.py, src/forge/verify.py, src/forge/gates.py, src/forge/cli.py, tests/test_config.py, tests/test_lifecycle.py, docs/en/workflow.md, docs/vi/workflow.md, docs/ja/workflow.md]
- [x] Exercise the portable prefix and use one execution contract for doctor, verification and evidence (REQ-portable-python-command) [scope: src/forge/config.py, src/forge/verify.py, src/forge/evidence.py, tests/test_evidence.py, docs/en/configuration.md, docs/vi/configuration.md, docs/ja/configuration.md]
- [x] Exercise test selection with and without xdist and adopt portable commands (REQ-portable-test-runner) [scope: scripts/test_runner.py, tests/test_evidence.py, .forge/config.yaml]
- [x] Lock down workflow wiring and failure diagnostics, run a disposable lifecycle through the CLI, capture all four cells (REQ-ci-lifecycle) [scope: .github/workflows/ci.yml, scripts/ci_lifecycle.py, tests/test_ci_lifecycle.py]
- [x] Verify shared CLI compatibility (REQ-phase-one) [scope: tests/test_phase_one.py]
