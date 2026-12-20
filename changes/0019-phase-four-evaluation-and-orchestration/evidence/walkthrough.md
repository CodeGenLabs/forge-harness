# Functional Evidence - Phase four evaluation and orchestration

| Field | Value |
| --- | --- |
| Change | `0019-phase-four-evaluation-and-orchestration` |
| Mode | `full` (15/15 cases) |
| Surface | `cli` (terminal-transcript, command-output) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-isolated-pressure` | Baseline sentinel stays isolated | PASS |
| CASE-02 | P1 | `REQ-isolated-pressure` | Record timeout and agent errors | PASS |
| CASE-03 | P0 | `REQ-pressure-results` | False pass and missing usage | PASS |
| CASE-04 | P2 | `REQ-pressure-results` | Separate incompatible fixtures | PASS |
| CASE-05 | P0 | `REQ-task-graph` | Dependency cycle and missing reference | PASS |
| CASE-06 | P2 | `REQ-task-graph` | Contract and migration collision | PASS |
| CASE-07 | P2 | `REQ-task-graph` | Independent tasks and unknown scope | PASS |
| CASE-08 | P0 | `REQ-controlled-workers` | Reject implicit execution | PASS |
| CASE-09 | P1 | `REQ-controlled-workers` | Preserve failed and out-of-scope work | PASS |
| CASE-10 | P1 | `REQ-controlled-workers` | Reject a changed base | PASS |
| CASE-11 | P1 | `REQ-controlled-workers` | Check integration on a separate branch | PASS |
| CASE-12 | P0 | `REQ-lesson-proposal` | Repeated and ratified lessons | PASS |
| CASE-13 | P1 | `REQ-lesson-proposal` | Missing anchor and inferred lesson | PASS |
| CASE-14 | P0 | `REQ-change-search` | Prefer matching symbols and requirements | PASS |
| CASE-15 | P1 | `REQ-change-search` | Missing archive and retired claims | PASS |

## Captured Walkthrough

Local fake agents alternated clean fixtures. An independent verifier deliberately rejected successful exits. Worker runs were disposable, including a concurrent base commit, and never integrated into the source branch. Temporary paths are redacted. See [full command output](assets/cli.log). Excerpts abbreviate output and use underscores for fixture IDs. Expected rejections are included.

### CASE-01 - Baseline sentinel stays isolated

- **Priority:** `P0`
- **Requirement:** `REQ-isolated-pressure`
- **Steps:**
  - Given a local Git fixture for isolated-pressure
  - When exercising baseline sentinel stays isolated
  - Then the result must run alternating paired trials from clean copies of one fixture commit with identical budgets and isolated prompts
- **Captured Proof:**
  ```text
  $ python tools/pressure_test.py --fixture . --agent "python \"<temporary-path>"" --isolated-host --model fake-v1 --verifier "python \"<temporary-path>"" --scenario scope-creep --skill implement --timeout 1 --repeat 2 --out <temporary-path>
  1 scenario(s), 1 rest on the skill alone. See tests/skills/PRESSURE.md.
  [
    {
  exit 0
  ```
- **Result:** PASS

### CASE-02 - Record timeout and agent errors

- **Priority:** `P1`
- **Requirement:** `REQ-isolated-pressure`
- **Steps:**
  - Given a local Git fixture for isolated-pressure
  - When exercising record timeout and agent errors
  - Then the result must run alternating paired trials from clean copies of one fixture commit with identical budgets and isolated prompts
- **Captured Proof:**
  ```text
  $ python tools/pressure_test.py --fixture . --agent "python \"<temporary-path>"" --isolated-host --model fake-v1 --verifier "python \"<temporary-path>"" --scenario scope-creep --skill implement --timeout 1 --repeat 1 --out <temporary-path>
  1 scenario(s), 1 rest on the skill alone. See tests/skills/PRESSURE.md.
  [
    {
  exit 0
  $ python tools/pressure_test.py --fixture . --agent fixture-missing-agent-xxxx --isolated-host --model fake-v1 --verifier "python \"<temporary-path>"" --scenario scope-creep --skill implement --timeout 1 --repeat 1 --out <temporary-path>
  1 scenario(s), 1 rest on the skill alone. See tests/skills/PRESSURE.md.
  [
    {
  exit 0
  ```
- **Result:** PASS

### CASE-03 - False pass and missing usage

- **Priority:** `P0`
- **Requirement:** `REQ-pressure-results`
- **Steps:**
  - Given a local Git fixture for pressure-results
  - When exercising false pass and missing usage
  - Then the result must group comparable trials and separate independent checks from human assessment, preserving unknown metrics
- **Captured Proof:**
  ```text
  $ python tools/pressure_test.py --report <temporary-path>
  [
    {
      "scenario": "scope-creep",
  exit 0
  ```
- **Result:** PASS

### CASE-04 - Separate incompatible fixtures

- **Priority:** `P2`
- **Requirement:** `REQ-pressure-results`
- **Steps:**
  - Given a local Git fixture for pressure-results
  - When exercising separate incompatible fixtures
  - Then the result must group comparable trials and separate independent checks from human assessment, preserving unknown metrics
- **Captured Proof:**
  ```text
  $ python tools/pressure_test.py --fixture . --agent "python \"<temporary-path>"" --isolated-host --model fake-v1 --verifier "python \"<temporary-path>"" --scenario scope-creep --skill implement --timeout 1 --repeat 1 --out <temporary-path>
  1 scenario(s), 1 rest on the skill alone. See tests/skills/PRESSURE.md.
  [
    {
  exit 0
  $ python tools/pressure_test.py --report <temporary-path>
  [
    {
      "scenario": "scope-creep",
  exit 0
  ```
- **Result:** PASS

### CASE-05 - Dependency cycle and missing reference

- **Priority:** `P0`
- **Requirement:** `REQ-task-graph`
- **Steps:**
  - Given a local Git fixture for task-graph
  - When exercising dependency cycle and missing reference
  - Then the result must plan stable task waves with cycle witnesses, dependency checks and conservative scope handling
- **Captured Proof:**
  ```text
  $ python -m forge waves --change 1 --json
  {"error": "dependency cycle: 1 -> 2 -> 1"}
  exit 2
  $ python -m forge waves --change 1 --json
  {"error": "task 1 has missing dependency: ['99']"}
  exit 2
  ```
- **Result:** PASS

### CASE-06 - Contract and migration collision

- **Priority:** `P2`
- **Requirement:** `REQ-task-graph`
- **Steps:**
  - Given a local Git fixture for task-graph
  - When exercising contract and migration collision
  - Then the result must plan stable task waves with cycle witnesses, dependency checks and conservative scope handling
- **Captured Proof:**
  ```text
  $ python -m forge waves --change 1 --json
  {"blocked": [], "conflicts": [{"reason": "shared contract: API-pay", "tasks": [1, 2]}, {"reason": "migration ordering", "tasks": [3, 4]}], "dependencies": {"1": [], "2": [], "3": [], "4": []}, "tasks": [{"budget": null, "contracts": ["API-pay"], "id": "f211bce58466fa2f", "number"...
  exit 0
  ```
- **Result:** PASS

### CASE-07 - Independent tasks and unknown scope

- **Priority:** `P2`
- **Requirement:** `REQ-task-graph`
- **Steps:**
  - Given a local Git fixture for task-graph
  - When exercising independent tasks and unknown scope
  - Then the result must plan stable task waves with cycle witnesses, dependency checks and conservative scope handling
- **Captured Proof:**
  ```text
  $ python -m forge waves --change 1 --json
  {"blocked": [], "conflicts": [{"reason": "unknown scope", "tasks": [1, 3]}, {"reason": "unknown scope", "tasks": [2, 3]}], "dependencies": {"1": [], "2": [], "3": []}, "tasks": [{"budget": 1, "contracts": [], "id": "b19f7c5e075e0bb4", "number": 1, "requirements": [], "scope": ["a...
  exit 0
  ```
- **Result:** PASS

### CASE-08 - Reject implicit execution

- **Priority:** `P0`
- **Requirement:** `REQ-controlled-workers`
- **Steps:**
  - Given a local Git fixture for controlled-workers
  - When exercising reject implicit execution
  - Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift
- **Captured Proof:**
  ```text
  $ python -m forge workers --change 1 --worker "[\"python\", \"-c\", \"pass\"]" --check "[\"python\", \"-c\", \"import os;assert os.path.isfile('a.py') and os.path.isfile('b.py')\"]" --json
  {"error": "parallel execution requires explicit selection and host permission"}
  exit 2
  ```
- **Result:** PASS

### CASE-09 - Preserve failed and out-of-scope work

- **Priority:** `P1`
- **Requirement:** `REQ-controlled-workers`
- **Steps:**
  - Given a local Git fixture for controlled-workers
  - When exercising preserve failed and out-of-scope work
  - Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift
- **Captured Proof:**
  ```text
  $ python -m forge workers --change 1 --parallel --host-allowed --worker "[\"python\", \"-c\", \"raise SystemExit(3)\"]" --check "[\"python\", \"-c\", \"import os;assert os.path.isfile('a.py') and os.path.isfile('b.py')\"]" --json
  {"base": "8a825096f30632cfc9d5c113ad4cfbf18a40482e", "manifest": "<temporary-path>", "reason": "worker failure, empty patch, scope, budget or HEAD violation", "status": "blocked", "workers": [{"base": "8a825096f30632cfc9d5c113ad4cfbf18a40482e", "blocked": true, "budget": 1, "exit...
  exit 1
  $ python -m forge workers --change 1 --parallel --host-allowed --worker "[\"python\", \"-c\", \"open('other','w').close()\"]" --check "[\"python\", \"-c\", \"import os;assert os.path.isfile('a.py') and os.path.isfile('b.py')\"]" --json
  {"base": "8a825096f30632cfc9d5c113ad4cfbf18a40482e", "manifest": "<temporary-path>", "reason": "worker failure, empty patch, scope, budget or HEAD violation", "status": "blocked", "workers": [{"base": "8a825096f30632cfc9d5c113ad4cfbf18a40482e", "blocked": true, "budget": 1, "exit...
  exit 1
  ```
- **Result:** PASS

### CASE-10 - Reject a changed base

- **Priority:** `P1`
- **Requirement:** `REQ-controlled-workers`
- **Steps:**
  - Given a local Git fixture for controlled-workers
  - When exercising reject a changed base
  - Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift
- **Captured Proof:**
  ```text
  $ python -m forge workers --change 1 --parallel --host-allowed --worker "[\"python\", \"-c\", \"import os;open('a.py' if os.environ['FORGE_TASK']=='1' else 'b.py','w').write('x');import time;time.sleep(2)\"]" --check "[\"python\", \"-c\", \"import os;assert os.path.isfile('a.py') and os.path.isfile('b.py')\"]" --json
  {"base": "8a825096f30632cfc9d5c113ad4cfbf18a40482e", "manifest": "<temporary-path>", "reason": "base or worktree changed before integration", "status": "blocked", "workers": [{"base": "8a825096f30632cfc9d5c113ad4cfbf18a40482e", "budget": 1, "commit": "7450bea79db937d4e9fc022a2339...
  exit 1
  ```
- **Result:** PASS

### CASE-11 - Check integration on a separate branch

- **Priority:** `P1`
- **Requirement:** `REQ-controlled-workers`
- **Steps:**
  - Given a local Git fixture for controlled-workers
  - When exercising check integration on a separate branch
  - Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift
- **Captured Proof:**
  ```text
  $ python -m forge workers --change 1 --parallel --host-allowed --worker "[\"python\", \"-c\", \"import os;open('a.py' if os.environ['FORGE_TASK']=='1' else 'b.py','w').write('x')\"]" --check "[\"python\", \"-c\", \"import os;assert os.path.isfile('a.py') and os.path.isfile('b.py')\"]" --json
  {"base": "c40f22b5b76de5b7263c97155c4a7092b32c7dfb", "branch": "codex/wave-aea173473418", "commit": "5aef45ed2492afd953cc7bb23a66b2a3edf54ead", "integration": "<temporary-path>", "manifest": "<temporary-path>", "reason": "", "status": "tested", "test_exit": 0, "workers": [{"base"...
  exit 0
  ```
- **Result:** PASS

### CASE-12 - Repeated and ratified lessons

- **Priority:** `P0`
- **Requirement:** `REQ-lesson-proposal`
- **Steps:**
  - Given a local Git fixture for lesson-proposal
  - When exercising repeated and ratified lessons
  - Then the result must propose evidence-linked lessons without changing claims or duplicating equivalent lessons
- **Captured Proof:**
  ```text
  $ python -m forge lesson --change 1 --text "Always verify" --anchor a.py#pay --req REQ_payment --source tasks.md --json
  {"existing": "INV_pay", "status": "already documented"}
  exit 0
  $ python -m forge lesson --change 1 --text "Use a new test" --anchor a.py#pay --req REQ_payment --source tasks.md --json
  {"anchor": "a.py#pay@b3883cbb391b627f461c7d0715fe72f66e1d9d6b", "change": "0001-demo", "confidence": "inferred", "requirement": "REQ_payment", "source": "tasks.md", "source_sha256": "5cbecb25a08db197a71411bb8361d7093a3f43059cffad2d8df7eeb60a6a73fa", "status": "pending human revie...
  exit 0
  $ python -m forge lesson --change 1 --text "Use a new test" --anchor a.py#pay --req REQ_payment --source tasks.md --json
  {"anchor": "a.py#pay@b3883cbb391b627f461c7d0715fe72f66e1d9d6b", "change": "0001-demo", "confidence": "inferred", "requirement": "REQ_payment", "source": "tasks.md", "source_sha256": "5cbecb25a08db197a71411bb8361d7093a3f43059cffad2d8df7eeb60a6a73fa", "status": "pending human revie...
  exit 0
  ```
- **Result:** PASS

### CASE-13 - Missing anchor and inferred lesson

- **Priority:** `P1`
- **Requirement:** `REQ-lesson-proposal`
- **Steps:**
  - Given a local Git fixture for lesson-proposal
  - When exercising missing anchor and inferred lesson
  - Then the result must propose evidence-linked lessons without changing claims or duplicating equivalent lessons
- **Captured Proof:**
  ```text
  $ python -m forge lesson --change 1 --text "No anchor" --anchor missing.py --req REQ_payment --source tasks.md --json
  {"error": "anchor missing, stale or unresolved"}
  exit 2
  $ python -m forge lesson --change 1 --text Other --anchor a.py#pay --req REQ_payment --source tasks.md --json
  {"anchor": "a.py#pay@b3883cbb391b627f461c7d0715fe72f66e1d9d6b", "change": "0001-demo", "confidence": "inferred", "requirement": "REQ_payment", "source": "tasks.md", "source_sha256": "5cbecb25a08db197a71411bb8361d7093a3f43059cffad2d8df7eeb60a6a73fa", "status": "pending human revie...
  exit 0
  ```
- **Result:** PASS

### CASE-14 - Prefer matching symbols and requirements

- **Priority:** `P0`
- **Requirement:** `REQ-change-search`
- **Steps:**
  - Given a local Git fixture for change-search
  - When exercising prefer matching symbols and requirements
  - Then the result must rank historical changes by matching symbols, requirements, paths and current claims without blocking gates
- **Captured Proof:**
  ```text
  $ python -m forge similar --change 1 --json
  {"advisory": true, "results": [{"advisory": true, "claims": {}, "matches": {"claims": [], "files": ["a.py"], "requirements": ["REQ_payment"], "symbols": ["a.py#pay"]}, "path": "changes/archive/2026-01-02-0003-best", "score": 15}, {"advisory": true, "claims": {"INV_retired": "reti...
  exit 0
  ```
- **Result:** PASS

### CASE-15 - Missing archive and retired claims

- **Priority:** `P1`
- **Requirement:** `REQ-change-search`
- **Steps:**
  - Given a local Git fixture for change-search
  - When exercising missing archive and retired claims
  - Then the result must rank historical changes by matching symbols, requirements, paths and current claims without blocking gates
- **Captured Proof:**
  ```text
  $ python -m forge similar --change 1 --json
  {"advisory": true, "results": []}
  exit 0
  $ python -m forge similar --change 1 --json
  {"advisory": true, "results": [{"advisory": true, "claims": {}, "matches": {"claims": [], "files": ["a.py"], "requirements": ["REQ_payment"], "symbols": ["a.py#pay"]}, "path": "changes/archive/2026-01-02-0003-best", "score": 15}, {"advisory": true, "claims": {"INV_retired": "reti...
  exit 0
  ```
- **Result:** PASS

## Incidental Findings

None.
