# Tasks
## File Structure
Six feature tasks with local tests and a shared CLI, no new production dependencies.
- [x] Bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest (REQ-tdd-proof) [scope: src/forge/tdd.py, tests/test_tdd.py]
- [x] Expose requirement scenarios, diff and evidence and record explicit per-requirement decisions (REQ-spec-review) [scope: src/forge/reviews.py, tests/test_reviews.py]
- [x] Keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews (REQ-technical-review) [scope: src/forge/reviews.py, tests/test_reviews.py]
- [x] Join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements (REQ-quality-matrix) [scope: src/forge/quality.py, src/forge/cli.py, src/forge/gates.py, src/forge/verify.py, tests/test_quality.py, docs/en/cli-reference.md, docs/vi/cli-reference.md, docs/ja/cli-reference.md]
- [x] Explain dependency-based selection and expand to full tests when fast selection is unsafe (REQ-incremental-tests) [scope: scripts/test_runner.py, tests/test_incremental.py, tests/test_evidence.py]
- [x] Report read-only claim and anchor health, priorities and ledger status (REQ-store-health) [scope: src/forge/health.py, tests/test_health.py]
