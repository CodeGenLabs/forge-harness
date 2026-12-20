# Functional Evidence - Phase three quality

| Field | Value |
| --- | --- |
| Change | `0018-phase-three-quality` |
| Mode | `full` (16/16 cases) |
| Surface | `cli` (terminal-transcript, command-output) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-tdd-proof` | Assertion then pass | PASS |
| CASE-02 | P1 | `REQ-tdd-proof` | Runner failures and missing tests | PASS |
| CASE-03 | P2 | `REQ-tdd-proof` | Changed test invalidates proof | PASS |
| CASE-04 | P0 | `REQ-spec-review` | Missing scenario prevents approval | PASS |
| CASE-05 | P2 | `REQ-spec-review` | Record a requested correction | PASS |
| CASE-06 | P0 | `REQ-technical-review` | Blocking technical finding | PASS |
| CASE-07 | P2 | `REQ-technical-review` | Stale approval | PASS |
| CASE-08 | P1 | `REQ-technical-review` | Branch review and round limit | PASS |
| CASE-09 | P0 | `REQ-quality-matrix` | Linked test without passing run | PASS |
| CASE-10 | P2 | `REQ-quality-matrix` | Multiple test and requirement links | PASS |
| CASE-11 | P2 | `REQ-quality-matrix` | Scoped quality gate | PASS |
| CASE-12 | P0 | `REQ-incremental-tests` | Shared dependency selection | PASS |
| CASE-13 | P2 | `REQ-incremental-tests` | Config, rename, deletion and stale index fallback | PASS |
| CASE-14 | P2 | `REQ-incremental-tests` | Compare selected and control failures | PASS |
| CASE-15 | P0 | `REQ-store-health` | Mixed anchor conditions | PASS |
| CASE-16 | P2 | `REQ-store-health` | Candidate and ledger separation | PASS |

## Captured Walkthrough

Temporary Git fixtures exercised pytest outcomes, a two-requirement change, a shared dependency with an intentionally failing control test, and a mixed-anchor claim. The health query left Git clean. See [full command output](assets/cli.log). Excerpts abbreviate output and use underscores for fixture IDs. Expected rejections are included.

### CASE-01 - Assertion then pass

- **Priority:** `P0`
- **Requirement:** `REQ-tdd-proof`
- **Steps:**
  - Given a local Git fixture for tdd-proof
  - When exercising assertion then pass
  - Then the result must bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest
- **Captured Proof:**
  ```text
  $ python -m forge tdd red --change 1 --task 1 --req REQ_first --node tests/test_demo.py::test_demo --json
  {"command": ["python", "-m", "pytest", "-q", "tests/test_demo.py::test_demo"], "exit": 1, "node": "tests/test_demo.py::test_demo", "phase": "red", "reason": "AssertionError", "req": "REQ_first", "status": "assertion", "task": 1, "task_digest": "1c85685ce288ce5e9788f5392066a271ef9...
  exit 0
  $ python -m forge tdd green --change 1 --task 1 --req REQ_first --node tests/test_demo.py::test_demo --json
  {"command": ["python", "-m", "pytest", "-q", "tests/test_demo.py::test_demo"], "exit": 0, "node": "tests/test_demo.py::test_demo", "phase": "green", "reason": "pytest node passed", "req": "REQ_first", "status": "pass", "task": 1, "task_digest": "1c85685ce288ce5e9788f5392066a271ef...
  exit 0
  ```
- **Result:** PASS

### CASE-02 - Runner failures and missing tests

- **Priority:** `P1`
- **Requirement:** `REQ-tdd-proof`
- **Steps:**
  - Given a local Git fixture for tdd-proof
  - When exercising runner failures and missing tests
  - Then the result must bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest
- **Captured Proof:**
  ```text
  $ python -m forge tdd red --change 1 --task 1 --req REQ_first --node tests/test_demo.py::test_demo --json
  {"command": ["python", "-m", "pytest", "-q", "tests/test_demo.py::test_demo"], "exit": 4, "node": "tests/test_demo.py::test_demo", "phase": "red", "reason": "collection failure", "req": "REQ_first", "status": "error", "task": 1, "task_digest": "1c85685ce288ce5e9788f5392066a271ef9...
  exit 1
  $ python -m forge tdd red --change 1 --task 1 --req REQ_first --node tests/test_demo.py::test_demo --json
  {"command": ["python", "-m", "pytest", "-q", "tests/test_demo.py::test_demo"], "exit": 4, "node": "tests/test_demo.py::test_demo", "phase": "red", "reason": "collection failure", "req": "REQ_first", "status": "error", "task": 1, "task_digest": "1c85685ce288ce5e9788f5392066a271ef9...
  exit 1
  $ python -m forge tdd red --change 1 --task 1 --req REQ_first --node tests/test_demo.py::test_demo --json
  {"command": ["python", "-m", "pytest", "-q", "tests/test_demo.py::test_demo"], "exit": 4, "node": "tests/test_demo.py::test_demo", "phase": "red", "reason": "requested node was not the single executed test", "req": "REQ_first", "status": "unknown", "task": 1, "task_digest": "1c85...
  exit 1
  $ python -m forge tdd red --change 1 --task 1 --req REQ_first --node tests/test_demo.py::test_demo --json
  {"command": ["python", "-m", "pytest", "-q", "tests/test_demo.py::test_demo"], "exit": 0, "node": "tests/test_demo.py::test_demo", "phase": "red", "reason": "pytest skipped or expected failure", "req": "REQ_first", "status": "skipped", "task": 1, "task_digest": "1c85685ce288ce5e9...
  exit 1
  ```
- **Result:** PASS

### CASE-03 - Changed test invalidates proof

- **Priority:** `P2`
- **Requirement:** `REQ-tdd-proof`
- **Steps:**
  - Given a local Git fixture for tdd-proof
  - When exercising changed test invalidates proof
  - Then the result must bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest
- **Captured Proof:**
  ```text
  $ python -m forge tdd list --change 1 --json
  {"records": [{"command": ["python", "-m", "pytest", "-q", "tests/test_demo.py::test_demo"], "exit": 4, "node": "tests/test_demo.py::test_demo", "phase": "red", "reason": "collection failure", "req": "REQ_first", "status": "error", "task": 1, "task_digest": "1c85685ce288ce5e9788f5...
  exit 0
  ```
- **Result:** PASS

### CASE-04 - Missing scenario prevents approval

- **Priority:** `P0`
- **Requirement:** `REQ-spec-review`
- **Steps:**
  - Given a local Git fixture for spec-review
  - When exercising missing scenario prevents approval
  - Then the result must expose requirement scenarios, diff and evidence and record explicit per-requirement decisions
- **Captured Proof:**
  ```text
  $ python -m forge review spec --change 1 --req REQ_first --verdict approve --reviewer fixture --evidence tests/test_demo.py --json
  {"error": "approval must cover every requirement scenario"}
  exit 2
  ```
- **Result:** PASS

### CASE-05 - Record a requested correction

- **Priority:** `P2`
- **Requirement:** `REQ-spec-review`
- **Steps:**
  - Given a local Git fixture for spec-review
  - When exercising record a requested correction
  - Then the result must expose requirement scenarios, diff and evidence and record explicit per-requirement decisions
- **Captured Proof:**
  ```text
  $ python -m forge review spec --change 1 --req REQ_first --verdict changes --reviewer fixture --evidence tests/test_demo.py --correction "cover missing behavior" --json
  {"correction": "cover missing behavior", "created": "2026-12-20T17:49:20.474619+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "33acea7077d82753cfa39e3b96da8c624ce12b1d52e501f83179b0dffceec56f", "paths": ["chan...
  exit 0
  $ python -m forge review spec --change 1 --req REQ_first --verdict approve --reviewer fixture --evidence tests/test_demo.py --scenario Demo --json
  {"correction": "", "created": "2026-12-20T17:49:21.026626+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "33acea7077d82753cfa39e3b96da8c624ce12b1d52e501f83179b0dffceec56f", "paths": ["changes/0001-demo/.forge.y...
  exit 0
  ```
- **Result:** PASS

### CASE-06 - Blocking technical finding

- **Priority:** `P0`
- **Requirement:** `REQ-technical-review`
- **Steps:**
  - Given a local Git fixture for technical-review
  - When exercising blocking technical finding
  - Then the result must keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews
- **Captured Proof:**
  ```text
  $ python -m forge review technical --change 1 --req REQ_first --verdict changes --reviewer fixture --evidence tests/test_demo.py --severity blocking --location demo.py:1 --reproduction "run demo" --correction "handle exception" --json
  {"correction": "handle exception", "created": "2026-12-20T17:49:21.531535+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "33acea7077d82753cfa39e3b96da8c624ce12b1d52e501f83179b0dffceec56f", "paths": ["changes/00...
  exit 0
  $ python -m forge review technical --change 1 --req REQ_first --verdict approve --reviewer fixture --evidence tests/test_demo.py --json
  {"correction": "", "created": "2026-12-20T17:49:22.054088+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "33acea7077d82753cfa39e3b96da8c624ce12b1d52e501f83179b0dffceec56f", "paths": ["changes/0001-demo/.forge.y...
  exit 0
  ```
- **Result:** PASS

### CASE-07 - Stale approval

- **Priority:** `P2`
- **Requirement:** `REQ-technical-review`
- **Steps:**
  - Given a local Git fixture for technical-review
  - When exercising stale approval
  - Then the result must keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews
- **Captured Proof:**
  ```text
  $ python -m forge review summary --change 1 --json
  {"branch": {}, "escalated": false, "spec": {"REQ_first": {"correction": "", "created": "2026-12-20T17:49:21.026626+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "33acea7077d82753cfa39e3b96da8c624ce12b1d52e501f...
  exit 0
  ```
- **Result:** PASS

### CASE-08 - Branch review and round limit

- **Priority:** `P1`
- **Requirement:** `REQ-technical-review`
- **Steps:**
  - Given a local Git fixture for technical-review
  - When exercising branch review and round limit
  - Then the result must keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews
- **Captured Proof:**
  ```text
  $ python -m forge review branch --change 1 --verdict approve --reviewer fixture --evidence tests/test_demo.py --json
  {"correction": "", "created": "2026-12-20T17:49:24.333580+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "16de815bd460b82ae891b72fee207c126a0dc0799d2cbbb588fb1191044e03fd", "paths": ["changes/0001-demo/.forge.y...
  exit 0
  $ python -m forge review branch --change 1 --verdict changes --reviewer fixture --evidence tests/test_demo.py --correction "needs work" --json
  {"correction": "needs work", "created": "2026-12-20T17:49:24.851091+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "16de815bd460b82ae891b72fee207c126a0dc0799d2cbbb588fb1191044e03fd", "paths": ["changes/0001-dem...
  exit 0
  $ python -m forge review branch --change 1 --verdict changes --reviewer fixture --evidence tests/test_demo.py --correction "needs work" --json
  {"correction": "needs work", "created": "2026-12-20T17:49:25.373451+00:00", "evidence": ["tests/test_demo.py"], "inputs": {"base": "5480114fad1c9cfab77c0a25d11ea437466ca132", "digest": "16de815bd460b82ae891b72fee207c126a0dc0799d2cbbb588fb1191044e03fd", "paths": ["changes/0001-dem...
  exit 0
  $ python -m forge review branch --change 1 --verdict changes --reviewer fixture --evidence tests/test_demo.py --correction "needs work" --json
  {"error": "review round limit reached; escalate to a human decision"}
  exit 2
  ```
- **Result:** PASS

### CASE-09 - Linked test without passing run

- **Priority:** `P0`
- **Requirement:** `REQ-quality-matrix`
- **Steps:**
  - Given a local Git fixture for quality-matrix
  - When exercising linked test without passing run
  - Then the result must join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements
- **Captured Proof:**
  ```text
  $ python -m forge matrix --change 1 --json
  {"blockers": ["REQ_first"], "branch": {}, "branch_required": false, "change": "0001-demo", "escalated": false, "rows": [{"evidence": {"spec": [], "technical": []}, "executed": false, "linked": true, "req": "REQ_first", "required": true, "reviews": {"spec": {}, "technical": {}}, "...
  exit 1
  ```
- **Result:** PASS

### CASE-10 - Multiple test and requirement links

- **Priority:** `P2`
- **Requirement:** `REQ-quality-matrix`
- **Steps:**
  - Given a local Git fixture for quality-matrix
  - When exercising multiple test and requirement links
  - Then the result must join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements
- **Captured Proof:**
  ```text
  $ python -m forge matrix --change 1 --json
  {"blockers": ["REQ_first"], "branch": {}, "branch_required": false, "change": "0001-demo", "escalated": false, "rows": [{"evidence": {"spec": [], "technical": []}, "executed": false, "linked": true, "req": "REQ_first", "required": true, "reviews": {"spec": {}, "technical": {}}, "...
  exit 1
  ```
- **Result:** PASS

### CASE-11 - Scoped quality gate

- **Priority:** `P2`
- **Requirement:** `REQ-quality-matrix`
- **Steps:**
  - Given a local Git fixture for quality-matrix
  - When exercising scoped quality gate
  - Then the result must join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements
- **Captured Proof:**
  ```text
  $ python -m forge matrix --change 1 --json
  {"blockers": [], "branch": {}, "branch_required": false, "change": "0001-demo", "escalated": false, "rows": [{"evidence": {"spec": ["tests/test_demo.py"], "technical": ["tests/test_demo.py"]}, "executed": true, "linked": true, "req": "REQ_first", "required": true, "reviews": {"sp...
  exit 0
  ```
- **Result:** PASS

### CASE-12 - Shared dependency selection

- **Priority:** `P0`
- **Requirement:** `REQ-incremental-tests`
- **Steps:**
  - Given a local Git fixture for incremental-tests
  - When exercising shared dependency selection
  - Then the result must explain dependency-based selection and expand to full tests when fast selection is unsafe
- **Captured Proof:**
  ```text
  $ python scripts/test_runner.py
  .                                                                        [100%]
  1 passed in 0.02s
  Targeted tests (1 files): tests/test_a.py
  exit 0
  ```
- **Result:** PASS

### CASE-13 - Config, rename, deletion and stale index fallback

- **Priority:** `P2`
- **Requirement:** `REQ-incremental-tests`
- **Steps:**
  - Given a local Git fixture for incremental-tests
  - When exercising config, rename, deletion and stale index fallback
  - Then the result must explain dependency-based selection and expand to full tests when fast selection is unsafe
- **Captured Proof:**
  ```text
  $ python scripts/test_runner.py
  .F                                                                       [100%]
  ================================== FAILURES ===================================
  _________________________________ test_other __________________________________
  exit 1
  $ python scripts/test_runner.py
  .F                                                                       [100%]
  ================================== FAILURES ===================================
  _________________________________ test_other __________________________________
  exit 1
  $ python scripts/test_runner.py
  .F                                                                       [100%]
  ================================== FAILURES ===================================
  _________________________________ test_other __________________________________
  exit 1
  ```
- **Result:** PASS

### CASE-14 - Compare selected and control failures

- **Priority:** `P2`
- **Requirement:** `REQ-incremental-tests`
- **Steps:**
  - Given a local Git fixture for incremental-tests
  - When exercising compare selected and control failures
  - Then the result must explain dependency-based selection and expand to full tests when fast selection is unsafe
- **Captured Proof:**
  ```text
  $ python scripts/test_runner.py --compare
  .                                                                        [100%]
  1 passed in 0.07s
  .F                                                                       [100%]
  exit 1
  ```
- **Result:** PASS

### CASE-15 - Mixed anchor conditions

- **Priority:** `P0`
- **Requirement:** `REQ-store-health`
- **Steps:**
  - Given a local Git fixture for store-health
  - When exercising mixed anchor conditions
  - Then the result must report read-only claim and anchor health, priorities and ledger status
- **Captured Proof:**
  ```text
  $ python -m forge health --json
  {"anchor_counts": {"fresh": 1, "missing": 2, "shifted": 1, "stale": 1}, "anchors": 5, "claim_counts": {"missing": 2}, "claims": 2, "priority": ["INV_mix"], "rows": [{"anchors": [{"anchor": "a.py#run@d738072cc02222a09665eec3cfac6e55d9600f7a", "baseline": "d738072cc02222a09665eec3c...
  exit 0
  ```
- **Result:** PASS

### CASE-16 - Candidate and ledger separation

- **Priority:** `P2`
- **Requirement:** `REQ-store-health`
- **Steps:**
  - Given a local Git fixture for store-health
  - When exercising candidate and ledger separation
  - Then the result must report read-only claim and anchor health, priorities and ledger status
- **Captured Proof:**
  ```text
  $ python -m forge health --json
  {"anchor_counts": {"fresh": 1, "missing": 2, "shifted": 1, "stale": 1}, "anchors": 5, "claim_counts": {"missing": 2}, "claims": 2, "priority": ["INV_mix"], "rows": [{"anchors": [{"anchor": "a.py#run@d738072cc02222a09665eec3cfac6e55d9600f7a", "baseline": "d738072cc02222a09665eec3c...
  exit 0
  ```
- **Result:** PASS

## Incidental Findings

None.
