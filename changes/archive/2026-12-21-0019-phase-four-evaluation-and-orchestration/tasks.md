# Tasks
## File Structure
Six local modules or extensions with focused fixtures, no new dependencies.
- [x] Run alternating paired trials from clean copies of one fixture commit with identical budgets and isolated prompts (REQ-isolated-pressure) [scope: tools/pressure_test.py, tests/test_pressure.py, tests/skills/PRESSURE.md]
- [x] Group comparable trials and separate independent checks from human assessment, preserving unknown metrics (REQ-pressure-results) [scope: tools/pressure_test.py, tests/test_pressure.py]
- [x] Plan stable task waves with cycle witnesses, dependency checks and conservative scope handling (REQ-task-graph) [scope: src/forge/waves.py, tests/test_waves.py]
- [x] Require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift (REQ-controlled-workers) [scope: src/forge/workers.py, tests/test_workers.py]
- [x] Propose evidence-linked lessons without changing claims or duplicating equivalent lessons (REQ-lesson-proposal) [scope: src/forge/learning.py, tests/test_learning.py]
- [x] Rank historical changes by matching symbols, requirements, paths and current claims without blocking gates (REQ-change-search) [scope: src/forge/learning.py, tests/test_learning.py, src/forge/cli.py, docs/en/cli-reference.md, docs/vi/cli-reference.md, docs/ja/cli-reference.md]
