# Functional Evidence - Phase two task orchestration

| Field | Value |
| --- | --- |
| Change | `0017-phase-two-task-orchestration` |
| Mode | `full` (15/15 cases) |
| Surface | `cli` (terminal-transcript, command-output) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-task-state` | Competing starts | PASS |
| CASE-02 | P1 | `REQ-task-state` | Evidence and completion | PASS |
| CASE-03 | P2 | `REQ-task-state` | Task edits | PASS |
| CASE-04 | P0 | `REQ-next-action` | Ambiguous changes | PASS |
| CASE-05 | P1 | `REQ-next-action` | Artifact and task progression | PASS |
| CASE-06 | P2 | `REQ-next-action` | Verification freshness | PASS |
| CASE-07 | P0 | `REQ-task-resume` | Recover RED | PASS |
| CASE-08 | P1 | `REQ-task-resume` | Invalid checkpoint | PASS |
| CASE-09 | P0 | `REQ-task-context` | Prioritized context | PASS |
| CASE-10 | P2 | `REQ-task-context` | Mandatory overflow | PASS |
| CASE-11 | P0 | `REQ-execution-profile` | Profile resolution | PASS |
| CASE-12 | P1 | `REQ-execution-profile` | Invalid profile | PASS |
| CASE-13 | P0 | `REQ-risk-escalation` | Escalate sensitive changes | PASS |
| CASE-14 | P2 | `REQ-risk-escalation` | Ignore incidental prose | PASS |
| CASE-15 | P1 | `REQ-risk-escalation` | Custom triggers | PASS |

## Captured Walkthrough

Real local Python CLI subprocesses ran in two disposable Git repositories on Windows. Cases 01–05 and 07–15 use a track B change with two tasks, a local invariant and a scoped Python test. Case 01 launches both processes concurrently. Case 03 swaps the task lines. Case 08 independently edits the test, switches branch and corrupts the checkpoint, restoring each input between calls. Cases 13–15 use a migration, a note and a configured path trigger. Case 06 uses the CI lifecycle fixture before and after committing a source edit without re-verifying. Nonzero exits below are expected rejections. Fixture-only identifiers below use underscores in place of hyphens so the repository trace scanner does not index them. The [original CLI transcripts](assets/cli.log) preserve exact output.

### CASE-01 - Competing starts

- **Priority:** `P0`
- **Requirement:** `REQ-task-state`
- **Steps:**
  - Given a local Forge project
  - When two sessions select the same task
  - Then only one can acquire it
- **Captured Proof:**
  ```text
  $ python -m forge task start --change 1 --task 1 --json
  {"evidence": "", "id": "a89db04ad0a92443", "last_error": "", "number": 1, "stage": "active", "state": "active"}
  exit 0
  $ python -m forge task start --change 1 --task 1 --json
  {"error": "[Errno 13] Permission denied"}
  exit 2
  ```
- **Result:** PASS

### CASE-02 - Evidence and completion

- **Priority:** `P1`
- **Requirement:** `REQ-task-state`
- **Steps:**
  - Given a local Forge project
  - When a task is reviewed
  - Then missing evidence is rejected and successful completion ticks only its checkbox
- **Captured Proof:**
  ```text
  $ python -m forge task resume --change 1 --task 1 --json
  {"evidence": "", "id": "a89db04ad0a92443", "last_error": "", "number": 1, "stage": "active", "state": "active"}
  exit 0
  $ python -m forge task review --change 1 --task 1 --evidence "pytest passed" --json
  {"evidence": "pytest passed", "id": "a89db04ad0a92443", "last_error": "", "number": 1, "stage": "review", "state": "review"}
  exit 0
  $ python -m forge task done --change 1 --task 1 --json
  {"error": "done requires evidence"}
  exit 2
  $ python -m forge task done --change 1 --task 1 --evidence "review accepted" --json
  {"evidence": "review accepted", "id": "a89db04ad0a92443", "last_error": "", "number": 1, "stage": "done", "state": "done"}
  exit 0
  $ python -m forge task list --change 1 --json
  {"change": "0001-demo", "tasks": [{"budget": 3, "id": "a89db04ad0a92443", "number": 1, "requirements": ["REQ_pay"], "scope": ["src/pay.py", "tests/test_pay.py"], "stage": "done", "state": "done", "text": "Pay (REQ_pay) [scope: src/pay.py, tests/test_pay.py] [budget: 3]"}, {"budget": null, "id": "b5dad2e4a8b78385", "number": 2, "requirements": ["REQ_ui"], "scope": ["src/ui.py"], "stage": "ready", "state": "ready", "text": "UI (REQ_ui) [scope: src/ui.py]"}]}
  exit 0
  ```
- **Result:** PASS

### CASE-03 - Task edits

- **Priority:** `P2`
- **Requirement:** `REQ-task-state`
- **Steps:**
  - Given a local Forge project
  - When tasks are reordered during execution
  - Then the stale selection cannot complete another task
- **Captured Proof:**
  ```text
  $ python -m forge task review --change 1 --task 2 --evidence ok --json
  {"error": "task order changed; reselect task"}
  exit 2
  $ python -m forge resume --json
  {"action": "rerun tests", "last_error": "expected 2, got 1", "next": {"action": "rerun_tests", "blockers": ["rerun tests"], "change": "0001-demo", "phase": "implement", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "implement", "task": 2}, "task": 2, "valid": false}
  exit 0
  ```
- **Result:** PASS

### CASE-04 - Ambiguous changes

- **Priority:** `P0`
- **Requirement:** `REQ-next-action`
- **Steps:**
  - Given a local Forge project
  - When zero or multiple changes exist
  - Then no change is selected automatically
- **Captured Proof:**
  ```text
  $ python -m forge next --json
  {"action": "create_change", "blockers": [], "change": null, "phase": "understand", "skill": "forge", "task": null}
  exit 0
  $ python -m forge next --json
  {"action": "select_change", "blockers": ["0001-demo", "0002-extra"], "change": null, "phase": "understand", "skill": "forge", "task": null}
  exit 0
  ```
- **Result:** PASS

### CASE-05 - Artifact and task progression

- **Priority:** `P1`
- **Requirement:** `REQ-next-action`
- **Steps:**
  - Given a local Forge project
  - When a spec is missing or a task is RED or blocked
  - Then recommend the missing artifact, a fix or waiting respectively
- **Captured Proof:**
  ```text
  $ python -m forge next --json
  {"action": "write_spec", "blockers": [], "change": "0001-demo", "phase": "spec", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "specify", "task": null}
  exit 0
  $ python -m forge next --json
  {"action": "fix_test", "blockers": [], "change": "0001-demo", "phase": "implement", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "implement", "task": 1}
  exit 0
  $ python -m forge task block --change 1 --task 1 --error "waiting for approval" --json
  {"evidence": "", "id": "a89db04ad0a92443", "last_error": "waiting for approval", "number": 1, "stage": "blocked", "state": "blocked"}
  exit 0
  $ python -m forge next --json
  {"action": "wait", "blockers": ["blocked task"], "change": "0001-demo", "phase": "implement", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "implement", "task": 1}
  exit 0
  ```
- **Result:** PASS

### CASE-06 - Verification freshness

- **Priority:** `P2`
- **Requirement:** `REQ-next-action`
- **Steps:**
  - Given a local Forge project
  - When a verified input changes
  - Then request fresh verification before approval
- **Captured Proof:**
  ```text
  $ python -m forge next --change 2 --json
  {"action": "await_approval", "blockers": ["G5 human approval"], "change": "0002-greeting", "phase": "sync", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "curate-knowledge", "task": null}
  exit 0
  $ python -m forge next --change 2 --json
  {"action": "verify", "blockers": ["stale verification report; changed inputs: head, index, workspace"], "change": "0002-greeting", "phase": "verify", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "forge", "task": null}
  exit 0
  ```
- **Result:** PASS

### CASE-07 - Recover RED

- **Priority:** `P0`
- **Requirement:** `REQ-task-resume`
- **Steps:**
  - Given a local Forge project
  - When a session restarts after a failure
  - Then identify the task, last failure and retry step
- **Captured Proof:**
  ```text
  $ python -m forge task red --change 1 --task 1 --evidence "pytest failed" --error "expected 2, got 1" --json
  {"evidence": "pytest failed", "id": "a89db04ad0a92443", "last_error": "expected 2, got 1", "number": 1, "stage": "red", "state": "active"}
  exit 0
  $ python -m forge resume --json
  {"action": "resume", "last_error": "expected 2, got 1", "next": {"action": "fix_test", "blockers": [], "change": "0001-demo", "phase": "implement", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "implement", "task": 1}, "task": 1, "valid": true}
  exit 0
  ```
- **Result:** PASS

### CASE-08 - Invalid checkpoint

- **Priority:** `P1`
- **Requirement:** `REQ-task-resume`
- **Steps:**
  - Given a local Forge project
  - When checkpoint inputs, branch or stored bytes change
  - Then avoid trusting stale results and offer recovery
- **Captured Proof:**
  ```text
  $ python -m forge resume --json
  {"action": "rerun tests", "last_error": "expected 2, got 1", "next": {"action": "rerun_tests", "blockers": ["rerun tests"], "change": "0001-demo", "phase": "implement", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "implement", "task": 1}, "task": 1, "valid": false}
  exit 0
  $ python -m forge resume --json
  {"action": "rerun tests", "last_error": "expected 2, got 1", "next": {"action": "rerun_tests", "blockers": ["rerun tests"], "change": "0001-demo", "phase": "implement", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "implement", "task": 1}, "task": 1, "valid": false}
  exit 0
  $ python -m forge resume --json
  {"action": "inspect checkpoint", "last_error": "Expecting property name enclosed in double quotes: line 1 column 2 (char 1)", "next": {"action": "inspect_checkpoint", "blockers": ["inspect checkpoint"], "change": "0001-demo", "phase": "implement", "policy": {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}, "skill": "implement", "task": null}, "task": null, "valid": false}
  exit 0
  ```
- **Result:** PASS

### CASE-09 - Prioritized context

- **Priority:** `P0`
- **Requirement:** `REQ-task-context`
- **Steps:**
  - Given a local Forge project
  - When requirements and scope have relevant claims and tests
  - Then rank local sources and distinguish untrusted claims
- **Captured Proof:**
  ```text
  $ python -m forge context --change 1 --task 1 --budget 400 --json
  {"budget": 400, "items": [{"kind": "task", "source": "changes/0001-demo/tasks.md#1", "text": "Pay (REQ_pay) [scope: src/pay.py, tests/test_pay.py] [budget: 3]", "tokens": 16}, {"drift": "unclassified", "kind": "invariant", "source": "docs/system/domain.md:1", "stale": null, "text": "INV_pay: Pay safely\nPayment must be authorized.", "tokens": 12}, {"kind": "symbol", "source": "src/pay.py#pay", "text": "pay", "tokens": 1}, {"kind": "symbol", "source": "tests/test_pay.py#test_pay", "text": "test_pay", "tokens": 2}, {"kind": "test", "source": "tests/test_pay.py", "text": "def test_pay(): pass\n", "tokens": 6}, {"kind": "scope", "source": "src/pay.py", "text": "def pay(): return 1\n", "tokens": 5}, {"kind": "scope", "source": "tests/test_pay.py", "text": "def test_pay(): pass\n", "tokens": 6}], "omitted": [], "overflow": false, "required_tokens": 28, "used_tokens": 48}
  exit 0
  ```
- **Result:** PASS

### CASE-10 - Mandatory overflow

- **Priority:** `P2`
- **Requirement:** `REQ-task-context`
- **Steps:**
  - Given a local Forge project
  - When budget cannot fit mandatory material
  - Then report required tokens and explicit omissions
- **Captured Proof:**
  ```text
  $ python -m forge context --change 1 --task 1 --budget 1 --json
  {"budget": 1, "items": [{"kind": "task", "source": "changes/0001-demo/tasks.md#1", "text": "Pay (REQ_pay) [scope: src/pay.py, tests/test_pay.py] [budget: 3]", "tokens": 16}], "omitted": [{"kind": "invariant", "reason": "exceeds remaining token budget", "source": "docs/system/domain.md:1", "tokens": 12}, {"kind": "symbol", "reason": "exceeds remaining token budget", "source": "src/pay.py#pay", "tokens": 1}, {"kind": "symbol", "reason": "exceeds remaining token budget", "source": "tests/test_pay.py#test_pay", "tokens": 2}, {"kind": "test", "reason": "exceeds remaining token budget", "source": "tests/test_pay.py", "tokens": 6}, {"kind": "scope", "reason": "exceeds remaining token budget", "source": "src/pay.py", "tokens": 5}, {"kind": "scope", "reason": "exceeds remaining token budget", "source": "tests/test_pay.py", "tokens": 6}], "overflow": true, "required_tokens": 28, "used_tokens": 16}
  exit 1
  ```
- **Result:** PASS

### CASE-11 - Profile resolution

- **Priority:** `P0`
- **Requirement:** `REQ-execution-profile`
- **Steps:**
  - Given a local Forge project
  - When no profile, quick, standard or critical is selected
  - Then show effective rules with sources preserving mandatory safeguards
- **Captured Proof:**
  ```text
  $ python -m forge policy --change 1 --json
  {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}
  exit 0
  $ python -m forge policy --change 1 --profile quick --json
  {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "quick", "profile_source": "cli", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "focused tests", "source": "profile:quick"}, {"rule": "targeted review", "source": "profile:quick"}, {"rule": "critical evidence", "source": "profile:quick"}]}
  exit 0
  $ python -m forge policy --change 1 --profile standard --json
  {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "cli", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}
  exit 0
  $ python -m forge policy --change 1 --profile critical --json
  {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "critical", "profile_source": "cli", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted and regression tests", "source": "profile:critical"}, {"rule": "independent review", "source": "profile:critical"}, {"rule": "full evidence", "source": "profile:critical"}]}
  exit 0
  ```
- **Result:** PASS

### CASE-12 - Invalid profile

- **Priority:** `P1`
- **Requirement:** `REQ-execution-profile`
- **Steps:**
  - Given a local Forge project
  - When an unknown profile is selected
  - Then reject it with a reason
- **Captured Proof:**
  ```text
  $ python -m forge policy --change 1 --profile invalid --json
  {"error": "invalid execution profile 'invalid'; choose quick, standard or critical"}
  exit 2
  ```
- **Result:** PASS

### CASE-13 - Escalate sensitive changes

- **Priority:** `P0`
- **Requirement:** `REQ-risk-escalation`
- **Steps:**
  - Given a local Forge project
  - When a migration or anchored sensitive file changes
  - Then require track C and enumerate missing artifacts
- **Captured Proof:**
  ```text
  $ python -m forge policy --change 1 --json
  {"blockers": ["track C required by risk evidence"], "evidence": [{"path": "migrations/001.sql", "reason": "migration path"}], "missing_artifacts": ["spec/**/*.md", "impact.md", "design.md", "verification.json"], "profile": "standard", "profile_source": "default", "required_track": "C", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}
  exit 1
  $ python -m forge gate analyze:post --change 1
  pass     trace.requirement_task_coverage
           WARNING changes/0001-demo/tasks.md: task(s) name REQ_pay, which this change's spec delta does not promise
           fix: harmless if REQ_pay is an existing requirement; otherwise the id is a typo and nothing will discharge it
           WARNING changes/0001-demo/tasks.md: task(s) name REQ_ui, which this change's spec delta does not promise
           fix: harmless if REQ_ui is an existing requirement; otherwise the id is a typo and nothing will discharge it
  BLOCK    policy.risk_escalation
           ERROR changes/0001-demo: track C required by risk evidence; missing: spec/**/*.md, impact.md, design.md, verification.json
           fix: raise the change track to C and complete its required artifacts

  analyze:post is blocked.
  exit 1
  ```
- **Result:** PASS

### CASE-14 - Ignore incidental prose

- **Priority:** `P2`
- **Requirement:** `REQ-risk-escalation`
- **Steps:**
  - Given a local Forge project
  - When notes mention a sensitive keyword
  - Then do not escalate on a keyword alone
- **Captured Proof:**
  ```text
  $ python -m forge policy --change 1 --json
  {"blockers": [], "evidence": [], "missing_artifacts": [], "profile": "standard", "profile_source": "default", "required_track": "B", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}
  exit 0
  ```
- **Result:** PASS

### CASE-15 - Custom triggers

- **Priority:** `P1`
- **Requirement:** `REQ-risk-escalation`
- **Steps:**
  - Given a local Forge project
  - When project-specific paths are configured
  - Then block insufficient tracks without downgrading any track
- **Captured Proof:**
  ```text
  $ python -m forge policy --change 1 --json
  {"blockers": ["track C required by risk evidence"], "evidence": [{"path": "migrations/001.sql", "reason": "migration path"}, {"path": "private/schema.py", "reason": "configured trigger private/**"}], "missing_artifacts": ["spec/**/*.md", "impact.md", "design.md", "verification.json"], "profile": "standard", "profile_source": "default", "required_track": "C", "rules": [{"rule": "TDD remains required", "source": "kernel: implement skill"}, {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"}, {"rule": "targeted tests", "source": "profile:standard"}, {"rule": "change review", "source": "profile:standard"}, {"rule": "critical evidence", "source": "profile:standard"}]}
  exit 1
  ```
- **Result:** PASS

## Incidental Findings

None.
