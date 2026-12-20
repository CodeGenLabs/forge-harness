# Tasks
## File Structure
One shared CLI and bounded local modules. Budget 6 feature tasks and documentation, no new dependencies.
- [x] Exclusive task lifecycle (REQ-task-state) [scope: src/forge/taskstate.py, tests/test_taskstate.py, src/forge/guard.py]
- [x] Read-only workflow recommendation (REQ-next-action) [scope: src/forge/next_action.py, src/forge/cli.py, tests/test_next_action.py, docs/en/cli-reference.md, docs/vi/cli-reference.md, docs/ja/cli-reference.md]
- [x] Worktree checkpoint recovery (REQ-task-resume) [scope: src/forge/taskstate.py, tests/test_taskstate.py]
- [x] Budgeted local context (REQ-task-context) [scope: src/forge/context.py, tests/test_context.py]
- [x] Execution policy provenance (REQ-execution-profile) [scope: src/forge/config.py, src/forge/policy.py, tests/test_policy.py]
- [x] Risk-based track gate (REQ-risk-escalation) [scope: src/forge/policy.py, src/forge/gates.py, tests/test_policy.py, tests/test_lifecycle.py]
