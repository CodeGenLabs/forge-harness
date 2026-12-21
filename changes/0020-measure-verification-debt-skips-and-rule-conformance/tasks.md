# Tasks
## File Structure
Three checks share one measurement module and fixture tests. No additional dependencies.
- [x] Compare ledger and Python debt markers (REQ-debt-delta) [scope: docs/system/DEBT.md, src/forge/measure.py, src/forge/verify.py, tests/test_measure.py]
- [x] Collect and compare full JUnit results (REQ-skip-delta) [scope: .forge/skip-baseline.json, .forge/config.yaml, scripts/test_runner.py, src/forge/measure.py, src/forge/verify.py, tests/test_measure.py]
- [x] Enforce claim-linked source rules and update documentation (REQ-claim-rules) [scope: .forge/rules/**, src/forge/measure.py, src/forge/gates.py, src/forge/verify.py, tests/test_measure.py, docs/en/workflow.md, docs/vi/workflow.md, docs/ja/workflow.md]
